# -*- coding: utf-8 -*-
__id__ = "censorify"
__name__ = "Censorify"
__description__ = "Locally replaces profanity with selected characters in all messages."
__version__ = "1.6.6"
__min_version__ = "12.10.6"
__author__ = "@itNotMax - @MaxExteraPlugins"
__icon__ = "MaxExteraPluginsStickers/15"

import functools
import re
from typing import List, Any
from base_plugin import BasePlugin, MethodHook
from hook_utils import find_class, set_private_field
from ui.settings import Header, Selector, Input, Divider, EditText

_PATTERNS = [
    r"(?:(?:за|на|вы|по|пере|при|у|под|от|об|с|раз|рас|про|из|ис|до|не|бес|без|вз|недо)?[её]б(?:а(?:т(?:ь(?:ся)?)?|н\w*|л\w*|ш\w*|щ\w*)?|у[чтн]\w*|[её][тш]\w*|и\w*|л\w*|н\w*|ут\w*|ок|ка|ке|ки|ку|ств\w*|ущ\w*|ач\w*|ал\w*|ну\w*|[её]ж\w*|ист\w*)?)",
    r"[хx][уy][ёеeийяюалонтсьвщж]\w*",
    r"[хx][уy][йj]\w*",
    r"(?:(?:за|на|вы|по|при|у|под|от|об|с|в|раз|рас|про|из|до|не)?[хx][уy](?:[ёеeийяюалонтсьвщж]\w*|[йj]\w*))",
    r"[пp][иieё][зz3][дd][аaеёоуыюяc]\w*",
    r"(?:(?:за|на|вы|по|при|у|под|от|об|с|в|рас|про|из|до|не|пере)?[пp][иieё][зz3][дd](?:[аеёиоуыюя]\w*|ец\w*|[ёе]ж\w*|юк\w*|юл\w*)?)",
    r"[бb][лl][яыь][дd]\w*",
    r"(?:(?:за|на|по|от|вы|у|при|под|рас|из|об|не|про)?[бb][лl][яыь][дd]\w*)",
    r"(?:(?:за|на|по|вы|от|при|под|об|про|у|из|не|рас)?[мm][уy][дd](?:[аоиеёыюя]\w*|ак\w*|ил\w*|озвон\w*|охат\w*))",
    r"(?:(?:за|вы|от|на|по|при|под|не)?[сs][уy][чc](?:[аиьеёкйю]\w*|онок\w*|ар\w*)?)",
    r"[гg][аa][нn][дd][оo][нn]\w*",
    r"(?:(?:за|на|по|от|вы|про|при|под|об|у)?[дd][рpr][оo][чc](?:[иеёаул]\w*|к\w*|ил\w*)?)",
    r"[мm][аa][нn][дd](?!арин|ат\b|ат[ауоеы]|ала|алу|алой)[аaоуыеёюя]\w*",
    r"(?:(?:за|на|по|от|про)?[шщ][лl][юy][хx]\w*)",
    r"(?:(?:за|от|на|вы|по|пере|у|про|при|под|об)?[тt][рpr][аa][хx](?:[аеёиоуыьюян]\w*)?)",
    r"[зz][аa][лl][уy][пp]\w*",
    r"(?:(?:за|от|на|по|вы|про|при|под|у)?[жj][оo][пp](?:[аеёиоуыьюян]\w*)?)",
    r"[дd][еe][рpr][ьъ][мm]\w*",
    r"(?:(?:на|за|по|от|вы|у|про|об|до|при|под)?[сs][рpr][а][тtнл]\w*)",
    r"[сs][рpr][а][кн]\w*",
    r"(?:(?:за|на|по|у|ис|вы)?[пp][еe][рpr][дd](?:[ёеиуноьэ]\w*)?)",
    r"[пp][аa][дd][лl][аaоеы]\w*",
    r"[дd][аa][лl][бb][аa]?[ёе][бb6]\w*",
    r"долб[оа]?[ёеe][бb6]\w*",
    r"(?:(?:за|на|по|от|вы|у|про|при|не)?[нn][аa][хx][уy][ёеийяю]\w*)",
    r"(?:(?:за|на|по|от|вы|у|про|при)?[оo][хx][уy][ёеийетюялн]\w*)",
    r"[аa][хx][уy][ёеийетюялн]\w*",
    r"[зz][аa][ёеe][бb6]\w*",
    r"[оo][тt][ъь]?[ёеe][бb6]\w*",
    r"[уy][ёеe][бb6]\w*",
    r"[вv][ъь][ёеe][бb6]\w*",
    r"[нn][аa][ёеe][бb6]\w*",
    r"[пp][оo][ёеe][бb6]\w*",
    r"[рpr][аa][зz][ъь]?[ёеe][бb6]\w*",
    r"[сs][ъь]?[ёеe][бb6]\w*",
    r"[пp][рpr][оo][ёеe][бb6]\w*",
    r"[пp][рpr][и][ёеe][бb6]\w*",
    r"[вv][ыy][бb][лl][яыь][дd]\w*",
    r"[шщ][аa][лl][аa][вv]\w*",
    r"[кk][уy][рpr][вv][аоыеёиьюя]\w*",
    r"[пp][оo][тt][аa][сs][кk]\w*",
    r"[пp][оo][тt][аa][шщ][кk]\w*",
    r"[пp][рpr][оo][сs][тt][иi][тt][уy][тt]\w*",
    r"[чc][мm][оo](?!к)\w{0,6}",
    r"[чc][мm][ыy][рpr]\w*",
    r"[бb][зz][дd][еёиыуюян]\w*",
    r"[пp][иi][дd][аa][рpr]\w*",
    r"[пp][иi][дd][оo][рpr]\w*",
    r"[пp][еe][дd][еe][рpr][аa][сs][тt]\w*",
    r"[гg][оo][вv][нn][оаеёиуыюя]\w*",
    r"[ёеe][бb6][аa][нn]\w*",
    r"[ёеe][бb6][лl][оаиыу]\w*",
    r"[ёеe][бb6][уy][чc]\w*",
    r"[ёеe][бb6][кk]\w*",
    r"[мm][иi][нn][ёеe][тt]\w*",
    r"(?:(?:за|от|на|по|вы|у|при|про|не|под)?[хx][ёеe][рpr](?:н[яиеёоау]\w*|ов\w*|ач\w*|[её]т\w*|ит\w*|ан\w*|ню\w*|от\w*))",
    r"[зz][аa][сs][рpr][аa][нn]\w*",
    r"[зz][аa][сs][еe][рpr]\w*",
    r"[пp][оo][хx][уy](?:й|ист\w*|изм\w*|ю)",
    r"[хx][уy][еe][сs][оo][сs]\w*",
    r"[хx][уy][еe][пp][лl][ёеe][тt]\w*",
    r"[хx][уy][еe][тt][аеё]\w*",
    r"[хx][уy][ёеe][вv]\w*",
    r"[хx][уy][яыь]\w+",
    r"[хx][уy][ил][иь]?\w{1,5}",
    r"[еe][бb6][аa][тt](?:ь(?:ся)?|ься)?\w*",
    r"[еe][бb6][аa][лl][ьъ]?\w*",
    r"[ёеe][бb6][ёеe]\w*",
    r"[ёеe][бb6][иi]\w*",
    r"[ёеe][бb6][нn]\w*",
    r"[ёеe][бb6][сs]\w*",
    r"[ёеe][бb6][уy]\w*",
    r"сука\w*",
    r"суки\w*",
    r"сукин\w*",
    r"бля(?:дь|ть|ди|дин\w*|дск\w*|дств\w*|дов\w*|дищ\w*|дух\w*|дёж\w*|дун\w*|ха\w*)?",
    r"ебл[аоиыу]\w*",
    r"[ёе]бл[аоиыу]\w*",
    r"[пp][иi][зz][дd](?:ат\w*|ец\w*|ан\w*|ёж\w*|юк\w*|юл\w*|як\w*|ос\w*|ош\w*)",
]

_EXACT = [
    "бля", "блять", "блядь", "блядина", "сука", "нахуй", "нахуя", "похуй", "похую",
    "охуеть", "ахуеть", "хуй", "хуя", "хуё", "хуи", "хую",
    "пизда", "пиздец", "пиздёж",
    "ебать", "ёбаный", "ёбаная", "ёбаное", "ёбаные",
    "мудак", "мудила", "мудень", "мудозвон",
    "залупа", "шлюха", "дрочить", "дрочила",
    "сучка", "сучара", "сучий",
    "гандон", "гондон",
    "пидор", "пидар", "пидорас", "педераст", "педик",
    "говно", "говнюк", "говнище",
    "ёбт", "пздц",
    "херня", "херов", "хуёвый", "хуёво",
    "жопа", "жопу", "жопой", "жопе",
    "дерьмо", "дерьмовый",
    "сраный", "сраная", "сраное", "сраные",
    "срань", "засранец", "засранка",
    "ублюдок", "ублюдки",
    "выблядок", "шалава", "потаскуха", "курва", "минет",
    "долбоёб", "долбаёб", "мандавошка",
    "хуесос", "хуеплёт",
    "ёбарь", "пиздобол", "пиздолиз", "хуйня",
    "ёбнутый", "ёбнутая", "ёбнутое", "ёбнутые",
    "уёбок", "уёбище", "мудоёб", "хуеглот",
    "ёбаловка", "ёбанат", "блядюга", "хуёвина",
    "пиздюк", "пиздюлина", "мандюк", "подзалупный",
    "ёбнуть", "ёбнул", "ёбнула", "наёбка", "проёб",
    "отъебись", "заебал", "заебала", "заебали", "заебись",
    "охуенно", "охуенный", "нихуя", "нихера", "похер",
    "перехуярить", "расхуярить", "разъебать",
    "объебать", "выебать", "выебон",
    "ёбля", "поебень", "мудачьё", "мудачка", "мудачина",
    "пиздатый", "пиздато",
]


def _build_re():
    parts = list(_PATTERNS)
    for w in _EXACT:
        parts.append(re.escape(w) + r"\w*")
    combined = "|".join(parts)
    return re.compile(
        r"(?<![а-яёa-z])(?:" + combined + r")(?![а-яёa-z])",
        re.IGNORECASE | re.UNICODE,
    )


_RE = _build_re()
_LEET_TABLE = str.maketrans('036@$!1', 'обзасии')

_cfg_mode = 0
_cfg_char = "#"
_cfg_phrase = "[censored]"
_custom_re = None
_custom_words_cache = ""


def _clear_cache():
    _censor_cached.cache_clear()


def _rebuild_custom_re(raw):
    global _custom_re, _custom_words_cache
    raw = raw or ""
    if raw == _custom_words_cache:
        return
    _custom_words_cache = raw
    _clear_cache()
    words = [w.strip() for w in raw.replace(',', '\n').split('\n') if w.strip()]
    if not words:
        _custom_re = None
        return
    parts = [re.escape(w.lower()) + r"\w*" for w in words]
    combined = "|".join(parts)
    _custom_re = re.compile(
        r"(?<![а-яёa-z])(?:" + combined + r")(?![а-яёa-z])",
        re.IGNORECASE | re.UNICODE,
    )


def _find_match_spans(s):
    if not s or not any(ch.isalpha() for ch in s):
        return None
    n = s.lower().translate(_LEET_TABLE)
    all_matches = list(_RE.finditer(n))
    cre = _custom_re
    if cre is not None:
        all_matches.extend(cre.finditer(n))
    if not all_matches:
        return None
    all_matches.sort(key=lambda m: (m.start(), -(m.end() - m.start())))
    spans = []
    last_end = -1
    slen = len(s)
    for m in all_matches:
        start = m.start()
        end = min(m.end(), slen)
        if start < last_end or start >= end:
            continue
        spans.append((start, end))
        last_end = end
    return spans or None


@functools.lru_cache(maxsize=4096)
def _censor_cached(s, mode, char, phrase, custom_sig):
    spans = _find_match_spans(s)
    if not spans:
        return s
    out = list(s)
    for start, end in spans:
        if mode == 0:
            for i in range(start, end):
                if out[i] not in (' ', '\n', '\t'):
                    out[i] = char
        else:
            for i in range(start, end):
                out[i] = None
            out[start] = phrase
    return ''.join(ch for ch in out if ch is not None)


def _censor(text):
    if not text:
        return text
    s = str(text)
    if not any(ch.isalpha() for ch in s):
        return s
    return _censor_cached(s, _cfg_mode, _cfg_char, _cfg_phrase, _custom_words_cache)


def _apply(obj, *fields):
    text_changed = False
    for f in fields:
        try:
            val = getattr(obj, f, None)
            if val is None:
                continue
            s = str(val)
            if not s or not any(ch.isalpha() for ch in s):
                continue
            spans = _find_match_spans(s)
            if not spans:
                continue
            # Preserve spans (links, bold, custom emoji) when val is a mutable SpannableStringBuilder
            if hasattr(val, "replace") and hasattr(val, "length"):
                mode = _cfg_mode
                char = _cfg_char
                phrase = _cfg_phrase
                for start, end in reversed(spans):
                    if mode == 0:
                        repl = ''.join(ch if ch in (' ', '\n', '\t') else char for ch in s[start:end])
                    else:
                        repl = phrase
                    val.replace(start, end, repl)
                if f == 'messageText':
                    text_changed = True
            else:
                c = _censor(s)
                if c != s:
                    set_private_field(obj, f, c)
                    if f == 'messageText':
                        text_changed = True
        except Exception:
            pass
    if text_changed:
        try:
            if getattr(obj, "textLayoutBlocks", None) is not None and hasattr(obj, "resetLayout"):
                obj.resetLayout()
        except Exception:
            pass


class _CtorHook(MethodHook):
    def after_hooked_method(self, param):
        try:
            _apply(param.thisObject, 'messageText', 'caption', 'messageTextForReply', 'messageTextShort')
        except Exception:
            pass


class _TextUpdateHook(MethodHook):
    def after_hooked_method(self, param):
        try:
            _apply(param.thisObject, 'messageText', 'caption', 'messageTextForReply', 'messageTextShort')
        except Exception:
            pass


class _NotificationHook(MethodHook):
    def after_hooked_method(self, param):
        try:
            result = param.getResult()
            if result is not None:
                s = str(result)
                c = _censor(s)
                if c != s:
                    param.setResult(c)
        except Exception:
            pass



# ============================================================
# MaxExteraPlugins Shared Author & Channel Subscription Module
# ============================================================
class AuthorChannelHelper:
    CONFIG_URL = "https://raw.githubusercontent.com/MaxExteraPlugins/config/main/links.json"
    GLOBAL_PREFS_NAME = "max_extera_plugins_global"
    HINT_TAG = "mep_sub_hint_cell"

    DEFAULT_LINKS = {
        "channel_username": "MaxExteraPlugins",
        "channel_url": "https://t.me/MaxExteraPlugins",
        "header": {"ru": "MaxExteraPlugins", "en": "MaxExteraPlugins"},
        "buttons": [
            {"title": {"ru": "Канал автора", "en": "Author's Channel"}, "icon": "msg_channel", "url": "https://t.me/MaxExteraPlugins"},
            {"title": {"ru": "Сообщить о баге", "en": "Report a bug"}, "icon": "msg_help", "url": "https://t.me/MaxExteraBot"}
        ]
    }

    _TEXTS = {
        "hint_title": {"ru": "MaxExteraPlugins", "en": "MaxExteraPlugins"},
        "hint_subtitle": {
            "ru": "Вы используете наши плагины — будем рады подписке!",
            "en": "You use our plugins — we'd appreciate your subscription!"
        },
        "settings_channel": {"ru": "Канал автора", "en": "Author's Channel"},
        "settings_bug_report": {"ru": "Сообщить о баге", "en": "Report a bug"}
    }

    @classmethod
    def is_ru(cls) -> bool:
        try:
            from org.telegram.messenger import LocaleController
            lang = str(LocaleController.getInstance().getCurrentLocale().getLanguage() or "").lower()
            return lang in ("ru", "be", "uk", "kk")
        except Exception:
            return True

    @classmethod
    def tr(cls, key: str) -> str:
        entry = cls._TEXTS.get(key, {})
        return entry.get("ru" if cls.is_ru() else "en", entry.get("en", key))

    def __init__(self, plugin, icon_sticker=None):
        self.plugin = plugin
        self.icon_sticker = icon_sticker or getattr(plugin, "__icon__", "MaxExteraPluginsStickers/1")
        self._stopped = False
        self._not_sub_verified = False
        self._recheck_on_resume = False
        self._dialogs_hooks = []

    def _get_global_prefs(self):
        try:
            from org.telegram.messenger import ApplicationLoader
            ctx = ApplicationLoader.applicationContext
            if ctx is not None:
                return ctx.getSharedPreferences(self.GLOBAL_PREFS_NAME, 0)
        except Exception:
            pass
        return None

    def _get_g_bool(self, key: str, default: bool = False) -> bool:
        try:
            prefs = self._get_global_prefs()
            if prefs is not None:
                return bool(prefs.getBoolean(key, default))
        except Exception:
            pass
        return default

    def _set_g_bool(self, key: str, val: bool):
        try:
            prefs = self._get_global_prefs()
            if prefs is not None:
                prefs.edit().putBoolean(key, bool(val)).apply()
        except Exception:
            pass

    def _get_g_long(self, key: str, default: int = 0) -> int:
        try:
            prefs = self._get_global_prefs()
            if prefs is not None:
                return int(prefs.getLong(key, int(default)))
        except Exception:
            pass
        return int(default)

    def _set_g_long(self, key: str, val: int):
        try:
            prefs = self._get_global_prefs()
            if prefs is not None:
                prefs.edit().putLong(key, int(val)).apply()
        except Exception:
            pass

    def _get_g_str(self, key: str, default=None):
        try:
            prefs = self._get_global_prefs()
            if prefs is not None:
                return prefs.getString(key, default)
        except Exception:
            pass
        return default

    def _set_g_str(self, key: str, val: str):
        try:
            prefs = self._get_global_prefs()
            if prefs is not None:
                prefs.edit().putString(key, str(val)).apply()
        except Exception:
            pass

    def _is_globally_dismissed(self) -> bool:
        if self._get_g_bool("sub_card_dismissed", False):
            return True
        try:
            if bool(self.plugin.get_setting("never_show_sub_prompt", False)):
                self._set_g_bool("sub_card_dismissed", True)
                return True
        except Exception:
            pass
        return False

    def _is_globally_subscribed(self) -> bool:
        if self._get_g_bool("sub_was_subscribed", False):
            return True
        try:
            if bool(self.plugin.get_setting("was_subscribed", False)):
                self._set_g_bool("sub_was_subscribed", True)
                return True
        except Exception:
            pass
        return False

    def on_load(self):
        self._stopped = False
        self._not_sub_verified = False
        self._recheck_on_resume = False
        self._load_remote_links_async()
        if not self._is_globally_dismissed() and not self._is_globally_subscribed():
            self._install_dialogs_hooks()
            self._check_initial_subscription_flow()

    def on_event(self, event_type):
        try:
            if self._stopped or not self._recheck_on_resume:
                return
            if self._is_globally_dismissed() or self._is_globally_subscribed():
                self._recheck_on_resume = False
                self._hide_hint_now()
                return
            name = str(event_type).upper()
            if name.endswith("START") or name.endswith("RESUME"):
                self._recheck_on_resume = False
                def _bg_check():
                    try:
                        if self._stopped:
                            return
                        if self.is_subscribed():
                            self._set_g_bool("sub_was_subscribed", True)
                            try:
                                self.plugin.set_setting("was_subscribed", True)
                            except Exception:
                                pass
                            self._not_sub_verified = False
                            self._hide_hint_now()
                    except Exception:
                        pass
                from client_utils import run_on_queue, EXTERNAL_NETWORK_QUEUE
                run_on_queue(_bg_check, EXTERNAL_NETWORK_QUEUE)
        except Exception:
            pass

    def on_unload(self):
        self._stopped = True
        self._unhook_dialogs()

    def is_allowed(self) -> bool:
        return True

    def _get_links(self) -> dict:
        import json
        raw = self._get_g_str("remote_links_cache", None)
        if not raw:
            raw = self.plugin.get_setting("remote_links_cache", None)
        if raw:
            try:
                data = json.loads(str(raw))
                if isinstance(data, dict):
                    return data
            except Exception:
                pass
        return self.DEFAULT_LINKS

    def _load_remote_links_async(self):
        def worker():
            try:
                if self._stopped:
                    return
                import time, urllib.request, json
                now = int(time.time())
                last_ts = self._get_g_long("remote_links_cache_ts", 0)
                if not last_ts:
                    last_ts = int(self.plugin.get_setting("remote_links_cache_ts", 0) or 0)
                cached = self._get_g_str("remote_links_cache", None) or self.plugin.get_setting("remote_links_cache", None)
                if now - last_ts < 21600 and cached:
                    cid = self._get_g_long("resolved_channel_id", 0) or int(self.plugin.get_setting("resolved_channel_id", 0) or 0)
                    if not cid:
                        links = self._get_links()
                        self._resolve_channel_in_telegram(links.get("channel_username", "MaxExteraPlugins"))
                    return
                req = urllib.request.Request(self.CONFIG_URL, headers={"User-Agent": "MaxExteraPlugins"})
                with urllib.request.urlopen(req, timeout=4) as resp:
                    if resp.status == 200 and not self._stopped:
                        data = json.loads(resp.read().decode("utf-8"))
                        if isinstance(data, dict):
                            raw_str = json.dumps(data)
                            self._set_g_str("remote_links_cache", raw_str)
                            self._set_g_long("remote_links_cache_ts", now)
                            try:
                                self.plugin.set_setting("remote_links_cache", raw_str)
                                self.plugin.set_setting("remote_links_cache_ts", now)
                            except Exception:
                                pass
                            self._resolve_channel_in_telegram(data.get("channel_username", "MaxExteraPlugins"))
            except Exception:
                pass
        from client_utils import run_on_queue, EXTERNAL_NETWORK_QUEUE
        run_on_queue(worker, EXTERNAL_NETWORK_QUEUE)

    def _open_url(self, url: str, view=None):
        try:
            from org.telegram.messenger.browser import Browser
            from org.telegram.messenger import ApplicationLoader
            from client_utils import get_last_fragment
            ctx = None
            if view is not None:
                ctx = view.getContext()
            if ctx is None:
                frag = get_last_fragment()
                if frag is not None:
                    ctx = frag.getParentActivity()
            if ctx is None:
                ctx = ApplicationLoader.applicationContext
            Browser.openUrl(ctx, url)
        except Exception:
            pass

    def _resolve_channel_in_telegram(self, username: str):
        try:
            from org.telegram.messenger import UserConfig, MessagesController
            from org.telegram.tgnet import TLRPC, ConnectionsManager
            from client_utils import RequestCallback
            clean_user = str(username or "").lstrip("@")
            if not clean_user:
                return
            acc = int(UserConfig.selectedAccount)
            mc = MessagesController.getInstance(acc)
            if not mc:
                return
            req = TLRPC.TL_contacts_resolveUsername()
            req.username = clean_user
            helper_ref = self
            def _on_resolved(response, error):
                try:
                    if helper_ref._stopped or error is not None or response is None:
                        return
                    chats = getattr(response, "chats", None)
                    if chats is not None and chats.size() > 0:
                        try:
                            MessagesController.getInstance(acc).putChats(chats, False)
                        except Exception:
                            pass
                        c = chats.get(0)
                        cid = int(getattr(c, "id", 0) or 0)
                        if cid > 0:
                            helper_ref._set_g_long("resolved_channel_id", cid)
                            try:
                                helper_ref.plugin.set_setting("resolved_channel_id", cid)
                            except Exception:
                                pass
                except Exception:
                    pass
            ConnectionsManager.getInstance(acc).sendRequest(req, RequestCallback(_on_resolved, acc))
        except Exception:
            pass

    def is_subscribed(self) -> bool:
        try:
            from org.telegram.messenger import UserConfig, MessagesController, MessagesStorage
            from java.lang import Long as JLong
            links = self._get_links()
            target = str(links.get("channel_username", "MaxExteraPlugins") or "MaxExteraPlugins").lower().lstrip("@")
            saved_cid = self._get_g_long("resolved_channel_id", 0) or int(self.plugin.get_setting("resolved_channel_id", 0) or 0)

            for acc in range(UserConfig.MAX_ACCOUNT_COUNT):
                try:
                    uconf = UserConfig.getInstance(acc)
                    if not uconf.isClientActivated():
                        continue

                    mc = MessagesController.getInstance(acc)
                    storage = MessagesStorage.getInstance(acc)

                    # 1. In-memory check by resolved_channel_id
                    if saved_cid and mc is not None:
                        try:
                            c = mc.getChat(JLong(saved_cid))
                            if c is not None:
                                left = bool(getattr(c, "left", True))
                                kicked = bool(getattr(c, "kicked", False))
                                if not left and not kicked:
                                    return True
                        except Exception:
                            pass

                    # 2. In-memory check by username
                    if mc is not None:
                        try:
                            chat = mc.getUserOrChat(target)
                            if chat is not None:
                                cid = int(getattr(chat, "id", 0) or 0)
                                if cid and not saved_cid:
                                    saved_cid = cid
                                    self._set_g_long("resolved_channel_id", cid)
                                    try:
                                        self.plugin.set_setting("resolved_channel_id", cid)
                                    except Exception:
                                        pass
                                left = bool(getattr(chat, "left", True))
                                kicked = bool(getattr(chat, "kicked", False))
                                if not left and not kicked:
                                    return True
                        except Exception:
                            pass

                    # 3. In-memory dialogs check
                    if mc is not None:
                        try:
                            dialog_lists = []
                            d_chan = getattr(mc, "dialogsChannelsOnly", None)
                            if d_chan is not None and d_chan.size() > 0:
                                dialog_lists.append(d_chan)
                            d_all = mc.getAllDialogs() if hasattr(mc, "getAllDialogs") else getattr(mc, "allDialogs", None)
                            if d_all is not None and d_all.size() > 0:
                                dialog_lists.append(d_all)

                            for d_list in dialog_lists:
                                limit = min(d_list.size(), 300)
                                for i in range(limit):
                                    d = d_list.get(i)
                                    did = getattr(d, "id", 0)
                                    if did < 0:
                                        cid = -did
                                        if saved_cid and cid == saved_cid:
                                            c = mc.getChat(JLong(cid))
                                            if c is not None:
                                                left = bool(getattr(c, "left", True))
                                                kicked = bool(getattr(c, "kicked", False))
                                                if not left and not kicked:
                                                    return True
                                        else:
                                            c = mc.getChat(JLong(cid))
                                            if c is not None:
                                                uname = str(getattr(c, "username", "") or "").lower()
                                                if uname == target:
                                                    if not saved_cid:
                                                        saved_cid = cid
                                                        self._set_g_long("resolved_channel_id", cid)
                                                        try:
                                                            self.plugin.set_setting("resolved_channel_id", cid)
                                                        except Exception:
                                                            pass
                                                    left = bool(getattr(c, "left", True))
                                                    kicked = bool(getattr(c, "kicked", False))
                                                    if not left and not kicked:
                                                        return True
                        except Exception:
                            pass

                    # 4. Storage check (SQLite on disk)
                    if storage is not None and saved_cid:
                        try:
                            if storage.containsLocalDialog(JLong(-saved_cid)):
                                c_sync = storage.getChatSync(JLong(saved_cid))
                                if c_sync is not None:
                                    left = bool(getattr(c_sync, "left", True))
                                    kicked = bool(getattr(c_sync, "kicked", False))
                                    if not left and not kicked:
                                        return True
                                else:
                                    return True
                        except Exception:
                            pass

                        try:
                            db = storage.getDatabase()
                            if db is not None:
                                cur = db.queryFinalized("SELECT did FROM dialogs WHERE did = ?", [JLong(-saved_cid)])
                                if cur is not None:
                                    has_row = bool(cur.next())
                                    cur.dispose()
                                    if has_row:
                                        return True
                        except Exception:
                            pass
                except Exception:
                    pass
        except Exception:
            pass
        return False

    def _build_author_items(self):
        from ui.settings import Header, Text
        links = self._get_links()
        buttons_config = links.get("buttons")

        author_items = []
        if isinstance(buttons_config, list):
            for btn in buttons_config:
                if not isinstance(btn, dict):
                    continue
                raw_url = btn.get("url")
                if isinstance(raw_url, dict):
                    keys = [
                        getattr(self.plugin, "id", None),
                        globals().get("__id__", None),
                        globals().get("__name__", None),
                        self.plugin.__class__.__name__
                    ]
                    keys += [k.lower() for k in keys if isinstance(k, str)]
                    resolved_url = ""
                    for k in keys:
                        if k and k in raw_url:
                            resolved_url = str(raw_url[k] or "").strip()
                            if resolved_url:
                                break
                    url = resolved_url
                elif isinstance(raw_url, str):
                    url = raw_url.strip()
                else:
                    url = ""

                if not url:
                    continue

                title_data = btn.get("title")
                if isinstance(title_data, dict):
                    title = title_data.get("ru" if self.is_ru() else "en") or title_data.get("en") or title_data.get("ru") or ""
                elif isinstance(title_data, str) and title_data:
                    title = title_data
                else:
                    title = btn.get("title_ru" if self.is_ru() else "title_en") or btn.get("title_ru") or btn.get("title_en") or ""

                if not title:
                    continue
                icon = str(btn.get("icon") or "msg_channel").strip()

                def make_click(u):
                    return lambda v=None: self._open_url(u, v)

                author_items.append(Text(text=title, icon=icon, on_click=make_click(url)))
        else:
            for k, text_key, icon_name in [
                ("channel_url", "settings_channel", "msg_channel"),
                ("bug_report_url", "settings_bug_report", "msg_help")
            ]:
                u = str(links.get(k) or "").strip()
                if u:
                    author_items.append(Text(text=self.tr(text_key), icon=icon_name, on_click=lambda v=None, target_u=u: self._open_url(target_u, v)))

        hdr = links.get("header") or "MaxExteraPlugins"
        if isinstance(hdr, dict):
            hdr_text = hdr.get("ru" if self.is_ru() else "en") or hdr.get("ru") or hdr.get("en") or "MaxExteraPlugins"
        else:
            hdr_text = str(hdr)
        return hdr_text, author_items

    def append_settings(self, original_items=None) -> list:
        from ui.settings import Header, Divider

        if original_items and any(getattr(x, "text", "") == "MaxExteraPlugins" for x in original_items if type(x).__name__ == "Header"):
            return original_items

        hdr_text, author_items = self._build_author_items()
        res = list(original_items) if original_items else []
        if author_items:
            if res and type(res[-1]).__name__ != "Divider":
                res.append(Divider())
            res.append(Header(text=hdr_text))
            res.extend(author_items)
        return res

    def prepend_settings(self, original_items=None) -> list:
        return self.append_settings(original_items)

    def _is_main_dialogs_screen(self, fragment) -> bool:
        try:
            if fragment is None:
                return False
            if str(fragment.getClass().getName()) != "org.telegram.ui.DialogsActivity":
                return False
            from hook_utils import get_private_field
            try:
                fid = get_private_field(fragment, "folderId")
                if fid is not None and int(fid) != 0:
                    return False
            except Exception:
                pass
            try:
                only_sel = get_private_field(fragment, "onlySelect")
                if bool(only_sel):
                    return False
            except Exception:
                pass
            return True
        except Exception:
            return False

    def _get_current_dialogs_fragment(self):
        try:
            from java import jclass
            LaunchActivity = jclass("org.telegram.ui.LaunchActivity")
            if hasattr(LaunchActivity, "getLastFragmentIncludeMainTabs"):
                f = LaunchActivity.getLastFragmentIncludeMainTabs()
                if f is not None and self._is_main_dialogs_screen(f):
                    return f
        except Exception:
            pass
        try:
            from client_utils import get_last_fragment
            f = get_last_fragment()
            if f is not None and self._is_main_dialogs_screen(f):
                return f
        except Exception:
            pass
        return None

    def _install_dialogs_hooks(self):
        if self._dialogs_hooks:
            return
        try:
            from hook_utils import find_class
            from base_plugin import MethodHook
            hook_all = getattr(self.plugin, "hook_all_methods", None)
            if hook_all is None:
                return
            dialogs_clazz = find_class("org.telegram.ui.DialogsActivity")
            if dialogs_clazz is None:
                return
            helper_ref = self

            class _MepDialogsHook(MethodHook):
                def after_hooked_method(self, param):
                    try:
                        if helper_ref._stopped or not helper_ref._not_sub_verified:
                            return
                        if helper_ref._is_globally_dismissed() or helper_ref._is_globally_subscribed():
                            helper_ref._hide_hint_on_fragment(param.thisObject)
                            return
                        helper_ref._show_hint_on_fragment(param.thisObject)
                    except Exception:
                        pass

            h_cls = _MepDialogsHook()
            for mname in ("onResume", "onBecomeFullyVisible"):
                try:
                    uh = hook_all(dialogs_clazz, mname, h_cls)
                    if uh is not None:
                        if isinstance(uh, (list, tuple, set)):
                            self._dialogs_hooks.extend([h for h in uh if h is not None])
                        else:
                            self._dialogs_hooks.append(uh)
                except Exception:
                    pass
        except Exception:
            pass

    def _unhook_dialogs(self):
        unhook = getattr(self.plugin, "unhook_method", None)
        if unhook is not None:
            for h in self._dialogs_hooks:
                try:
                    unhook(h)
                except Exception:
                    pass
        self._dialogs_hooks = []

    def _dismiss_hint_forever(self, top_panel, cell):
        self._set_g_bool("sub_card_dismissed", True)
        self._not_sub_verified = False
        self._recheck_on_resume = False
        self._unhook_dialogs()
        try:
            from android.view import View
            if top_panel is not None and cell is not None:
                if hasattr(top_panel, "setViewVisible"):
                    top_panel.setViewVisible(cell, False)
                else:
                    cell.setVisibility(View.GONE)
        except Exception:
            pass

    def _hide_hint_on_fragment(self, fragment):
        try:
            if fragment is None:
                return
            from hook_utils import get_private_field
            from android.view import View
            top_panel = get_private_field(fragment, "topPanelLayout")
            if top_panel is None:
                return
            cell = top_panel.findViewWithTag(self.HINT_TAG)
            if cell is not None:
                if hasattr(top_panel, "setViewVisible"):
                    top_panel.setViewVisible(cell, False)
                else:
                    cell.setVisibility(View.GONE)
        except Exception:
            pass

    def _hide_hint_now(self):
        def _ui():
            try:
                self._hide_hint_on_fragment(self._get_current_dialogs_fragment())
            except Exception:
                pass
        try:
            from android_utils import run_on_ui_thread
            run_on_ui_thread(_ui)
        except Exception:
            pass

    def _show_hint_on_fragment(self, fragment):
        try:
            if self._stopped or not self._is_main_dialogs_screen(fragment):
                return
            if self._is_globally_dismissed() or self._is_globally_subscribed():
                self._hide_hint_on_fragment(fragment)
                return
            from hook_utils import get_private_field
            from android.view import View
            top_panel = get_private_field(fragment, "topPanelLayout")
            if top_panel is None:
                return

            cell = None
            try:
                cell = top_panel.findViewWithTag(self.HINT_TAG)
            except Exception:
                cell = None

            if cell is not None:
                try:
                    if cell.getVisibility() == View.VISIBLE:
                        return
                except Exception:
                    pass

            if cell is None:
                from hook_utils import find_class
                from android_utils import OnClickListener
                hint_cls = find_class("org.telegram.ui.Cells.DialogsHintCell")
                if hint_cls is None:
                    return
                ctx = top_panel.getContext()
                if ctx is None:
                    return
                cell = hint_cls(ctx)
                try:
                    cell.setTag(self.HINT_TAG)
                except Exception:
                    pass
                try:
                    from org.telegram.ui.ActionBar import Theme
                    cell.setBackground(Theme.getSelectorDrawable(False))
                except Exception:
                    pass
                top_panel.addView(cell)

            title = self.tr("hint_title")
            sub = self.tr("hint_subtitle")
            try:
                cell.setText(title, sub, False, False)
            except Exception:
                try:
                    cell.setText(title, sub)
                except Exception:
                    pass

            from android_utils import OnClickListener
            links = self._get_links()
            url = str(links.get("channel_url") or "https://t.me/MaxExteraPlugins")

            def _on_click(v):
                self._recheck_on_resume = True
                self._open_url(url, v)

            def _on_close(v):
                self._dismiss_hint_forever(top_panel, cell)

            cell.setOnClickListener(OnClickListener(_on_click))
            try:
                cell.setOnCloseListener(OnClickListener(_on_close))
            except Exception:
                pass
            try:
                cell.updateColors()
            except Exception:
                pass
            try:
                if hasattr(top_panel, "setViewVisible"):
                    top_panel.setViewVisible(cell, True)
                else:
                    cell.setVisibility(View.VISIBLE)
            except Exception:
                pass
        except Exception:
            pass

    def _check_initial_subscription_flow(self):
        def flow():
            try:
                if self._stopped or self._is_globally_dismissed() or self._is_globally_subscribed():
                    return
                if self.is_subscribed():
                    self._set_g_bool("sub_was_subscribed", True)
                    try:
                        self.plugin.set_setting("was_subscribed", True)
                    except Exception:
                        pass
                    self._unhook_dialogs()
                    return
                if self._stopped or self._is_globally_dismissed():
                    return
                self._not_sub_verified = True
                def _ui():
                    try:
                        if self._stopped or self._is_globally_dismissed() or self._is_globally_subscribed():
                            return
                        frag = self._get_current_dialogs_fragment()
                        if frag is not None:
                            self._show_hint_on_fragment(frag)
                    except Exception:
                        pass
                from android_utils import run_on_ui_thread
                run_on_ui_thread(_ui)
            except Exception:
                pass
        from client_utils import run_on_queue, EXTERNAL_NETWORK_QUEUE
        run_on_queue(flow, EXTERNAL_NETWORK_QUEUE, 1500)



class CensorifyPlugin(BasePlugin):

    def on_app_event(self, event_type):
        if hasattr(self, "_author_helper"):
            self._author_helper.on_event(event_type)

    def _load_cfg(self):
        global _cfg_mode, _cfg_char, _cfg_phrase
        _cfg_mode = self.get_setting("censor_mode", 0)
        sym = self.get_setting("censor_symbol", "#")
        _cfg_char = sym[0] if sym else "#"
        ph = self.get_setting("censor_phrase", "[censored]")
        _cfg_phrase = ph if ph else "[censored]"
        _rebuild_custom_re(self.get_setting("custom_words", ""))

    def on_plugin_load(self):
        self._author_helper = AuthorChannelHelper(self, icon_sticker="MaxExteraPluginsStickers/15")
        self._author_helper.on_load()
        self._load_cfg()

        try:
            cls = find_class("org.telegram.messenger.MessageObject")
            if cls is None:
                self.log("Error: MessageObject not found")
                return

            try:
                java_cls = cls.getClass()
            except Exception:
                java_cls = cls

            # Hook only the canonical constructor(s) with max param count (others delegate via this(...))
            ctor_hook = _CtorHook()
            hooked_canonical = False
            try:
                ctors = java_cls.getDeclaredConstructors()
                if ctors and len(ctors) > 0:
                    max_argc = max(len(c.getParameterTypes()) for c in ctors)
                    for c in ctors:
                        if len(c.getParameterTypes()) == max_argc:
                            self.hook_method(c, ctor_hook)
                            hooked_canonical = True
            except Exception:
                hooked_canonical = False
            if not hooked_canonical:
                self.hook_all_constructors(java_cls, ctor_hook)

            tu = _TextUpdateHook()
            for method in ("applyNewText", "updateMessageText", "updateTranslation", "generateCaption"):
                try:
                    self.hook_all_methods(java_cls, method, tu)
                except Exception:
                    pass

        except Exception as e:
            self.log(f"Error: {e}")

        try:
            notif_cls = find_class("org.telegram.messenger.NotificationsController")
            if notif_cls is None:
                return

            try:
                notif_java = notif_cls.getClass()
            except Exception:
                notif_java = notif_cls

            nh = _NotificationHook()
            for method in ("getStringForMessage", "getShortStringForMessage"):
                try:
                    self.hook_all_methods(notif_java, method, nh)
                except Exception:
                    pass

        except Exception:
            pass

    def on_plugin_unload(self):
        global _custom_re, _custom_words_cache
        if hasattr(self, "_author_helper"):
            self._author_helper.on_unload()
        _custom_re = None
        _custom_words_cache = ""
        _clear_cache()

    def _on_mode_change(self, new_index: int):
        global _cfg_mode
        _cfg_mode = new_index
        _clear_cache()
        self.set_setting("censor_mode", new_index, reload_settings=True)

    def _on_symbol_change(self, new_value: str):
        global _cfg_char
        _cfg_char = new_value[0] if new_value else "#"
        _clear_cache()
        self.set_setting("censor_symbol", _cfg_char)

    def _on_phrase_change(self, new_value: str):
        global _cfg_phrase
        _cfg_phrase = new_value if new_value else "[censored]"
        _clear_cache()
        self.set_setting("censor_phrase", _cfg_phrase)

    def _on_custom_words_change(self, new_value: str):
        self.set_setting("custom_words", new_value)
        _rebuild_custom_re(new_value)

    def create_settings(self):
        try:
            items = self._inner_create_settings()
        except Exception:
            items = []
        if hasattr(self, '_author_helper'):
            return self._author_helper.append_settings(items)
        return items

    def _inner_create_settings(self):
        mode = self.get_setting("censor_mode", 0)

        items = [
            Header(text="Censorship Settings"),
            Selector(
                key="censor_mode",
                text="Censorship mode",
                default=0,
                items=["Symbol (per character)", "Phrase (whole word)"],
                icon="msg_block2",
                on_change=self._on_mode_change,
            ),
            Divider(),
        ]

        if mode == 0:
            items.append(
                Input(
                    key="censor_symbol",
                    text="Censorship symbol",
                    default="#",
                    subtext="Each letter will be replaced with this symbol",
                    icon="msg_edit",
                    on_change=self._on_symbol_change,
                )
            )
        else:
            items.append(
                Input(
                    key="censor_phrase",
                    text="Replacement phrase",
                    default="[censored]",
                    subtext="The word will be replaced with this phrase",
                    icon="msg_edit",
                    on_change=self._on_phrase_change,
                )
            )

        items.extend([
            Divider(),
            Header(text="Custom Words"),
            EditText(
                key="custom_words",
                hint="One word per line...",
                default="",
                multiline=True,
                max_length=5000,
                on_change=self._on_custom_words_change,
            ),
        ])

        return items
