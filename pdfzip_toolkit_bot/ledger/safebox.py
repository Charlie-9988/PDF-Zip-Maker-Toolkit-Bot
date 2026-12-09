# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │        Unified MongoDB (Motor) database layer                │
# ├─────────────────────────────────────────────────────────────┤
# │  Merge of: PDF BOT ledger/safebox.py (RoxySafebox) +          │
# │            ZIP BOT modules/roxybot_database.py                │
# │            (RoxyBotDatabase)                                  │
# │  Rule ref: C7 - ONE Motor-based layer, migration-safe schema  │
# ├─────────────────────────────────────────────────────────────┤
# │  Unified user document schema (collection: users):            │
# │   id, name, join_date, lang, banned, banned_by, ban_reason,   │
# │   beta, thumb, api, fname, capt, zip_count, pdf_count,        │
# │   extractions, files_extracted, bytes_extracted,              │
# │   unzip_fmt, unzip_pwds (Phase 2 /unzip fields, now wired up)  │
# │  Unified group/chat document schema (collection: groups):      │
# │   id, title, join_date, banned                                │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                           │
# └─────────────────────────────────────────────────────────────┘

import datetime
from core.corestate import dataBASE
from core.nexus import settings
from typing import Dict, Any, Tuple
from motor.motor_asyncio import AsyncIOMotorClient


class RoxySafebox:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_db()
        return cls._instance

    def _init_db(self):
        self._client = None
        self.db = None
        self.col = None   # users collection
        self.grp = None    # groups collection

    def _ensure_connected(self):
        if not dataBASE.MONGODB_URI:
            return
        if self._client is None:
            try:
                self._client = AsyncIOMotorClient(dataBASE.MONGODB_URI)
                # Prefer the unified DATABASE_NAME, fall back to the historic PDF BOT db name
                db_name = settings.DATABASE_NAME or "roxybasicneedbot-pdftool"
                self.db = self._client[db_name]
                self.col = self.db.users
                self.grp = self.db.groups
            except Exception as e:
                from tracer import logger
                logger.debug(f"⚠️ MongoDB connection init warning: {e}")

    # ------------------------------------------------------------------
    # Core user / group lifecycle (ported from RoxySafebox, unchanged API)
    # ------------------------------------------------------------------
    def new_user(self, id: int, name: str, lang_code: str) -> Dict[str, Any]:
        user_info = {
            "id": id,
            "name": name,
            "join_date": datetime.date.today().isoformat(),
            "zip_count": 0,
            "pdf_count": 0,
        }
        if lang_code and lang_code != settings.DEFAULT_LANG:
            user_info["lang"] = lang_code
        return user_info

    def new_group(self, id: int, title: str) -> dict:
        return dict(id=id, title=title, join_date=datetime.date.today().isoformat())

    async def add_user(self, id: int, name: str, lang_code: str) -> None:
        self._ensure_connected()
        if self.col is not None:
            try:
                import asyncio
                user = self.new_user(id, name, lang_code)
                await asyncio.wait_for(self.col.update_one({"id": int(id)}, {"$setOnInsert": user}, upsert=True), timeout=5.0)
            except Exception as e:
                from tracer import logger
                logger.debug(f"⚠️ MongoDB add_user error: {e}")

    async def delete_user(self, id: int) -> None:
        self._ensure_connected()
        if self.col is not None:
            try:
                import asyncio
                await asyncio.wait_for(self.col.delete_one({'id': int(id)}), timeout=5.0)
            except Exception as e:
                from tracer import logger
                logger.debug(f"⚠️ MongoDB delete_user error: {e}")

    async def is_user_exist(self, id: int) -> bool:
        self._ensure_connected()
        if self.col is None:
            return False
        try:
            import asyncio
            user = await asyncio.wait_for(self.col.find_one({'id': int(id)}), timeout=5.0)
            return True if user else False
        except Exception as e:
            from tracer import logger
            logger.debug(f"⚠️ MongoDB is_user_exist error: {e}")
            return False

    async def get_user_data(self, id: int) -> dict:
        self._ensure_connected()
        if self.col is None:
            return {}
        try:
            import asyncio
            user = await asyncio.wait_for(self.col.find_one({'id': int(id)}), timeout=5.0)
            return user or {}
        except Exception as e:
            from tracer import logger
            logger.debug(f"⚠️ MongoDB get_user_data error: {e}")
            return {}

    async def get_all_users(self):
        self._ensure_connected()
        if self.col is None:
            return
        return self.col.find({})

    async def get_banned(self) -> Tuple[list, list]:
        self._ensure_connected()
        if self.col is None:
            return [], []
        try:
            b_users = []
            async for user in self.col.find({"$or": [{'banned': True}, {'is_banned': True}]}):
                b_users.append(user['id'])
            b_chats = []
            if self.grp is not None:
                async for chat in self.grp.find({'banned': True}):
                    b_chats.append(chat['id'])
            return b_users, b_chats
        except Exception as e:
            from tracer import logger
            logger.debug(f"⚠️ MongoDB get_banned error: {e}")
            return [], []

    async def set_key(self, id: int, key: str, value: Any, typ: str = "user") -> None:
        self._ensure_connected()
        cluster = self.col if typ == "user" else self.grp
        if cluster is not None:
            try:
                import asyncio
                await asyncio.wait_for(cluster.update_one({'id': int(id)}, {'$set': {key: value}}, upsert=True), timeout=5.0)
            except Exception as e:
                from tracer import logger
                logger.debug(f"⚠️ MongoDB set_key error: {e}")

    async def get_key(self, id: int, key: str, typ: str = "user") -> Any:
        self._ensure_connected()
        cluster = self.col if typ == "user" else self.grp
        if cluster is not None:
            try:
                import asyncio
                data = await asyncio.wait_for(cluster.find_one({'id': int(id)}), timeout=5.0)
                return data.get(key, False) if data else False
            except Exception as e:
                from tracer import logger
                logger.debug(f"⚠️ MongoDB get_key error: {e}")
                return False
        return False

    async def dlt_key(self, id: int, key: str, typ: str = "user") -> None:
        self._ensure_connected()
        cluster = self.col if typ == "user" else self.grp
        if cluster is not None:
            try:
                import asyncio
                await asyncio.wait_for(cluster.update_one({'id': int(id)}, {'$unset': {key: ""}}), timeout=5.0)
            except Exception as e:
                from tracer import logger
                logger.debug(f"⚠️ MongoDB dlt_key error: {e}")

    async def add_chat(self, id: int, title: str) -> None:
        self._ensure_connected()
        if self.grp is not None:
            try:
                import asyncio
                chat = self.new_group(id, title)
                await asyncio.wait_for(self.grp.update_one({"id": int(id)}, {"$setOnInsert": chat}, upsert=True), timeout=5.0)
            except Exception as e:
                from tracer import logger
                logger.debug(f"⚠️ MongoDB add_chat error: {e}")

    async def is_chat_exist(self, id: int) -> bool:
        self._ensure_connected()
        if self.grp is None:
            return False
        try:
            import asyncio
            chat = await asyncio.wait_for(self.grp.find_one({'id': int(id)}), timeout=5.0)
            return True if chat else False
        except Exception as e:
            from tracer import logger
            logger.debug(f"⚠️ MongoDB is_chat_exist error: {e}")
            return False

    async def get_all_chats(self):
        self._ensure_connected()
        if self.grp is None:
            return
        return self.grp.find({})

    async def get_beta(self) -> list:
        self._ensure_connected()
        if self.col is None:
            return []
        try:
            beta_users = []
            async for user in self.col.find({'beta': True}):
                beta_users.append(user['id'])
            return beta_users
        except Exception as e:
            from tracer import logger
            logger.debug(f"⚠️ MongoDB get_beta error: {e}")
            return []

    async def get_db_size(self) -> int:
        self._ensure_connected()
        if self.db is None:
            return 0
        try:
            import asyncio
            stats = await asyncio.wait_for(self.db.command("dbstats"), timeout=5.0)
            return stats.get("dataSize", 0)
        except Exception as e:
            from tracer import logger
            logger.debug(f"⚠️ MongoDB get_db_size error: {e}")
            return 0

    async def total_users_count(self) -> int:
        self._ensure_connected()
        if self.col is None:
            return 0
        try:
            import asyncio
            return await asyncio.wait_for(self.col.count_documents({}), timeout=5.0)
        except Exception as e:
            from tracer import logger
            logger.debug(f"⚠️ MongoDB total_users_count error: {e}")
            return 0

    async def total_chat_count(self) -> int:
        self._ensure_connected()
        if self.grp is None:
            return 0
        try:
            import asyncio
            return await asyncio.wait_for(self.grp.count_documents({}), timeout=5.0)
        except Exception as e:
            from tracer import logger
            logger.debug(f"⚠️ MongoDB total_chat_count error: {e}")
            return 0

    # ------------------------------------------------------------------
    # Ported from ZIP BOT's RoxyBotDatabase (rule C7 merge) - archive /
    # thumbnail / ban counters, now backed by the SAME `users` collection
    # instead of a second `roxybot_users` collection.
    # ------------------------------------------------------------------
    async def increment_zip_count(self, user_id: int) -> None:
        await self.set_key(user_id, "zip_count", (await self.get_key(user_id, "zip_count") or 0) + 1)

    async def increment_pdf_count(self, user_id: int) -> None:
        await self.set_key(user_id, "pdf_count", (await self.get_key(user_id, "pdf_count") or 0) + 1)

    async def get_user_stats(self, user_id: int) -> dict:
        return await self.get_user_data(user_id)

    async def get_total_users(self) -> int:
        return await self.total_users_count()

    async def set_thumbnail(self, user_id: int, file_id: str) -> None:
        await self.set_key(user_id, "thumb", file_id)

    async def get_thumbnail(self, user_id: int):
        val = await self.get_key(user_id, "thumb")
        return val or None

    async def delete_thumbnail(self, user_id: int) -> None:
        await self.dlt_key(user_id, "thumb")

    async def ban_user(self, user_id: int, banned_by: int, reason: str = None) -> None:
        self._ensure_connected()
        if self.col is not None:
            try:
                import asyncio
                await asyncio.wait_for(self.col.update_one(
                    {'id': int(user_id)},
                    {'$set': {"banned": True, "banned_by": banned_by, "ban_reason": reason}},
                    upsert=True,
                ), timeout=5.0)
            except Exception as e:
                from tracer import logger
                logger.debug(f"⚠️ MongoDB ban_user error: {e}")

    async def unban_user(self, user_id: int) -> None:
        self._ensure_connected()
        if self.col is not None:
            try:
                import asyncio
                await asyncio.wait_for(self.col.update_one(
                    {'id': int(user_id)},
                    {'$set': {"banned": False}, '$unset': {"banned_by": "", "ban_reason": ""}},
                ), timeout=5.0)
            except Exception as e:
                from tracer import logger
                logger.debug(f"⚠️ MongoDB unban_user error: {e}")

    async def is_banned(self, user_id: int) -> bool:
        data = await self.get_user_data(user_id)
        return bool(data.get("banned") or data.get("is_banned"))

    async def get_ban_info(self, user_id: int) -> dict:
        data = await self.get_user_data(user_id)
        if data.get("banned") or data.get("is_banned"):
            return {
                "is_banned": True,
                "reason": data.get("ban_reason", "No reason provided"),
                "banned_by": data.get("banned_by"),
            }
        return {"is_banned": False, "reason": None, "banned_by": None}

    # ------------------------------------------------------------------
    # /unzip (Phase 2, rules N3/N8) - per-user default output format and
    # the encrypted saved-password vault. The encryption itself lives in
    # archive/unzip/passwords.py; this layer only stores/retrieves the
    # already-encrypted strings and the plain format-name setting, and
    # never logs anything.
    # ------------------------------------------------------------------
    async def get_unzip_format(self, user_id: int):
        val = await self.get_key(user_id, "unzip_fmt")
        return val or None

    async def set_unzip_format(self, user_id: int, fmt: str) -> None:
        await self.set_key(user_id, "unzip_fmt", fmt)

    async def clear_unzip_format(self, user_id: int) -> None:
        await self.dlt_key(user_id, "unzip_fmt")

    async def add_saved_password(self, user_id: int, encrypted_pwd: str) -> None:
        self._ensure_connected()
        if self.col is not None:
            try:
                import asyncio
                await asyncio.wait_for(self.col.update_one(
                    {'id': int(user_id)},
                    {'$push': {'unzip_pwds': encrypted_pwd}},
                    upsert=True,
                ), timeout=5.0)
            except Exception as e:
                from tracer import logger
                logger.debug(f"⚠️ MongoDB add_saved_password error: {e}")

    async def get_saved_passwords(self, user_id: int) -> list:
        data = await self.get_user_data(user_id)
        return data.get("unzip_pwds", []) or []

    async def delete_saved_password(self, user_id: int, index: int) -> bool:
        pwds = await self.get_saved_passwords(user_id)
        if 0 <= index < len(pwds):
            pwds.pop(index)
            await self.set_key(user_id, "unzip_pwds", pwds)
            return True
        return False

    async def clear_saved_passwords(self, user_id: int) -> None:
        await self.dlt_key(user_id, "unzip_pwds")

    # ------------------------------------------------------------------
    # /unzip (Phase 2, rule N8) - per-user and global extraction counters.
    # ------------------------------------------------------------------
    async def bump_extraction_stats(self, user_id: int, files: int = 0, bytes_: int = 0) -> None:
        """Called once per completed /unzip extraction (rule N8)."""
        self._ensure_connected()
        if self.col is not None:
            try:
                import asyncio
                await asyncio.wait_for(self.col.update_one(
                    {'id': int(user_id)},
                    {'$inc': {"extractions": 1, "files_extracted": files, "bytes_extracted": bytes_}},
                    upsert=True,
                ), timeout=5.0)
            except Exception as e:
                from tracer import logger
                logger.debug(f"⚠️ MongoDB bump_extraction_stats error: {e}")

    async def get_global_extraction_stats(self) -> dict:
        """Aggregate extractions/files_extracted/bytes_extracted across every
        user - shown in /stats and the admin dashboard (rule N8)."""
        self._ensure_connected()
        empty = {"extractions": 0, "files_extracted": 0, "bytes_extracted": 0}
        if self.col is None:
            return empty
        try:
            import asyncio
            pipeline = [{"$group": {
                "_id": None,
                "extractions": {"$sum": {"$ifNull": ["$extractions", 0]}},
                "files_extracted": {"$sum": {"$ifNull": ["$files_extracted", 0]}},
                "bytes_extracted": {"$sum": {"$ifNull": ["$bytes_extracted", 0]}},
            }}]
            cursor = self.col.aggregate(pipeline)
            result = await asyncio.wait_for(cursor.to_list(length=1), timeout=5.0)
            if result:
                r = result[0]
                return {
                    "extractions": r.get("extractions", 0),
                    "files_extracted": r.get("files_extracted", 0),
                    "bytes_extracted": r.get("bytes_extracted", 0),
                }
            return empty
        except Exception as e:
            from tracer import logger
            logger.debug(f"⚠️ MongoDB get_global_extraction_stats error: {e}")
            return empty


db = RoxySafebox()
