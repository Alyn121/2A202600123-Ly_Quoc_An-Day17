"""
Long-Term Profile Memory - Redis + JSON Fallback

Lưu trữ thông tin lâu dài về người dùng (tên, sở thích, dị ứng, v.v.).
Hỗ trợ 2 backends:
  - Redis (ưu tiên): nhanh, hỗ trợ TTL, atomic operations
  - JSON file (fallback): khi không có Redis

Hỗ trợ conflict handling: khi user sửa fact cũ, fact mới được ưu tiên.
"""

import json
import os
from datetime import datetime
from typing import Any, Optional

try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False


class LongTermProfileMemory:
    """Long-term profile memory hỗ trợ Redis (primary) và JSON (fallback)."""

    def __init__(
        self,
        filepath: str = "data/user_profile.json",
        redis_url: Optional[str] = None,
        redis_prefix: str = "agent:profile",
        ttl: Optional[int] = None,
    ):
        """
        Khởi tạo long-term profile memory.

        Args:
            filepath: Đường dẫn file JSON (fallback backend).
            redis_url: Redis connection URL (vd: "redis://localhost:6379/0").
                       Nếu None, đọc từ env REDIS_URL. Nếu không có → dùng JSON.
            redis_prefix: Prefix cho Redis keys.
            ttl: Time-to-live (giây) cho sensitive data trong Redis. None = không expire.
        """
        self.filepath = filepath
        self.redis_prefix = redis_prefix
        self.ttl = ttl
        self._redis_client: Optional[Any] = None
        self._backend = "json"  # default

        # Thử kết nối Redis
        redis_url = redis_url or os.getenv("REDIS_URL")
        if redis_url and REDIS_AVAILABLE:
            try:
                self._redis_client = redis.from_url(
                    redis_url, decode_responses=True
                )
                self._redis_client.ping()
                self._backend = "redis"
                print(f"[INFO] Long-term profile: Redis backend ({redis_url})")
            except (redis.ConnectionError, redis.RedisError) as e:
                print(f"[WARN] Redis không khả dụng ({e}), dùng JSON fallback.")
                self._redis_client = None
                self._backend = "json"
        elif redis_url and not REDIS_AVAILABLE:
            print("[WARN] Package 'redis' chưa cài. Dùng JSON fallback.")
        
        # In-memory cache (dùng cho cả 2 backends)
        self._profile: dict[str, Any] = {}
        self._conflict_log: list[dict] = []
        self.load()

    @property
    def backend_name(self) -> str:
        """Trả về tên backend đang dùng."""
        return self._backend

    # ─── Load / Save ───────────────────────────────────────────────

    def load(self) -> None:
        """Load profile từ backend (Redis hoặc JSON)."""
        if self._backend == "redis":
            self._load_from_redis()
        else:
            self._load_from_json()

    def save(self) -> None:
        """Lưu profile xuống backend (Redis hoặc JSON)."""
        if self._backend == "redis":
            self._save_to_redis()
        else:
            self._save_to_json()

    # ─── Redis operations ──────────────────────────────────────────

    def _load_from_redis(self) -> None:
        """Load profile từ Redis."""
        try:
            profile_key = f"{self.redis_prefix}:facts"
            conflict_key = f"{self.redis_prefix}:conflicts"

            # Load profile facts (Redis Hash)
            profile_data = self._redis_client.hgetall(profile_key)
            self._profile = {}
            for k, v in profile_data.items():
                try:
                    self._profile[k] = json.loads(v)
                except (json.JSONDecodeError, TypeError):
                    self._profile[k] = v

            # Load conflict log (Redis List → JSON strings)
            conflict_data = self._redis_client.lrange(conflict_key, 0, -1)
            self._conflict_log = []
            for item in conflict_data:
                try:
                    self._conflict_log.append(json.loads(item))
                except (json.JSONDecodeError, TypeError):
                    pass

        except redis.RedisError as e:
            print(f"[ERROR] Redis load failed: {e}")
            self._profile = {}
            self._conflict_log = []

    def _save_to_redis(self) -> None:
        """Lưu profile xuống Redis."""
        try:
            profile_key = f"{self.redis_prefix}:facts"
            conflict_key = f"{self.redis_prefix}:conflicts"

            # Save profile facts (Redis Hash)
            pipe = self._redis_client.pipeline()
            pipe.delete(profile_key)
            if self._profile:
                hash_data = {
                    k: json.dumps(v, ensure_ascii=False)
                    for k, v in self._profile.items()
                }
                pipe.hset(profile_key, mapping=hash_data)
                if self.ttl:
                    pipe.expire(profile_key, self.ttl)

            # Save conflict log (Redis List)
            pipe.delete(conflict_key)
            for entry in self._conflict_log:
                pipe.rpush(conflict_key, json.dumps(entry, ensure_ascii=False))

            pipe.execute()

        except redis.RedisError as e:
            print(f"[ERROR] Redis save failed: {e}. Falling back to JSON.")
            self._save_to_json()

    # ─── JSON operations ──────────────────────────────────────────

    def _load_from_json(self) -> None:
        """Load profile từ file JSON."""
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self._profile = data.get("profile", {})
                    self._conflict_log = data.get("conflict_log", [])
            except (json.JSONDecodeError, IOError):
                self._profile = {}
                self._conflict_log = []

    def _save_to_json(self) -> None:
        """Lưu profile xuống file JSON."""
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "profile": self._profile,
                    "conflict_log": self._conflict_log,
                },
                f,
                ensure_ascii=False,
                indent=2,
            )

    # ─── CRUD operations ──────────────────────────────────────────

    def get_profile(self) -> dict[str, Any]:
        """Lấy toàn bộ profile."""
        return dict(self._profile)

    def get_fact(self, key: str) -> Optional[Any]:
        """
        Lấy một fact cụ thể.

        Args:
            key: Tên fact (vd: "name", "allergy", "favorite_food")

        Returns:
            Giá trị fact hoặc None nếu không tìm thấy.
        """
        # Khi dùng Redis, có thể đọc trực tiếp từ Redis cho real-time data
        if self._backend == "redis":
            try:
                val = self._redis_client.hget(
                    f"{self.redis_prefix}:facts", key
                )
                if val is not None:
                    try:
                        return json.loads(val)
                    except (json.JSONDecodeError, TypeError):
                        return val
                return None
            except redis.RedisError:
                pass
        return self._profile.get(key)

    def update_fact(self, key: str, value: Any) -> dict:
        """
        Cập nhật hoặc thêm một fact. Nếu fact đã tồn tại với giá trị khác,
        ghi nhận conflict và ưu tiên giá trị mới.

        Args:
            key: Tên fact
            value: Giá trị mới

        Returns:
            Dict chứa thông tin về việc update (có conflict hay không)
        """
        result = {"key": key, "new_value": value, "conflict": False}

        if key in self._profile and self._profile[key] != value:
            # Ghi nhận conflict
            old_value = self._profile[key]
            result["conflict"] = True
            result["old_value"] = old_value

            conflict_entry = {
                "timestamp": datetime.now().isoformat(),
                "key": key,
                "old_value": old_value,
                "new_value": value,
                "action": "overwrite_with_new",
            }
            self._conflict_log.append(conflict_entry)

        self._profile[key] = value
        self.save()
        return result

    def delete_fact(self, key: str) -> bool:
        """
        Xóa một fact. Hỗ trợ "right to be forgotten".

        Args:
            key: Tên fact cần xóa

        Returns:
            True nếu xóa thành công, False nếu không tìm thấy.
        """
        if key in self._profile:
            del self._profile[key]

            # Xóa trực tiếp trên Redis nếu có
            if self._backend == "redis":
                try:
                    self._redis_client.hdel(
                        f"{self.redis_prefix}:facts", key
                    )
                except redis.RedisError:
                    pass

            self.save()
            return True
        return False

    def get_conflict_log(self) -> list[dict]:
        """Lấy log các conflict đã xảy ra."""
        return list(self._conflict_log)

    def get_formatted(self) -> str:
        """Format profile thành string cho prompt injection."""
        if not self._profile:
            return "Chưa có thông tin profile nào."

        lines = [f"[Backend: {self._backend.upper()}]"]
        for key, value in self._profile.items():
            lines.append(f"- {key}: {value}")
        return "\n".join(lines)

    def clear(self) -> None:
        """Xóa toàn bộ profile và conflict log."""
        self._profile.clear()
        self._conflict_log.clear()

        # Xóa trên Redis nếu có
        if self._backend == "redis":
            try:
                self._redis_client.delete(
                    f"{self.redis_prefix}:facts",
                    f"{self.redis_prefix}:conflicts",
                )
            except redis.RedisError:
                pass

        self.save()

    def set_ttl(self, seconds: int) -> None:
        """
        Đặt TTL cho profile data trên Redis.
        Hữu ích cho sensitive data (PII).

        Args:
            seconds: Thời gian sống (giây). 0 = xóa TTL.
        """
        if self._backend == "redis":
            try:
                profile_key = f"{self.redis_prefix}:facts"
                if seconds > 0:
                    self._redis_client.expire(profile_key, seconds)
                    self.ttl = seconds
                else:
                    self._redis_client.persist(profile_key)
                    self.ttl = None
            except redis.RedisError as e:
                print(f"[ERROR] Không thể set TTL: {e}")

    def __repr__(self) -> str:
        return (
            f"LongTermProfileMemory("
            f"backend={self._backend}, "
            f"facts={len(self._profile)}, "
            f"ttl={self.ttl})"
        )
