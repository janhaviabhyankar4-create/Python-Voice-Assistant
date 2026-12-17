import os 
import re
import unicodedata
import webbrowser
from urllib.parse import quote_plus
from dotenv import load_dotenv
from google import genai
from datetime import datetime
from zoneinfo import ZoneInfo
import pyttsx3
import speech_recognition as sr
load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

#query = "python voice assistant"
#search_url = f"https://www.google.com/search?q={quote_plus(query)}"
#webbrowser.open (search_url)

engine = pyttsx3.init()
engine.setProperty("rate", 175)

LANGUAGES = {
    "english": {
        "speech_code": "en-US",
        "label": "English",
        "native_name": "English",
        "aliases": ("english", "अंग्रेज़ी", "અંગ્રેજી", "ਅੰਗਰੇਜ਼ੀ"),
    },
    "hindi": {
        "speech_code": "hi-IN",
        "label": "Hindi",
        "native_name": "हिंदी",
        "aliases": ("hindi", "हिंदी", "હિન્દી", "ਹਿੰਦੀ"),
    },
    "gujarati": {
        "speech_code": "gu-IN",
        "label": "Gujarati",
        "native_name": "ગુજરાતી",
        "aliases": ("gujarati", "गुजराती", "ગુજરાતી", "ਗੁਜਰਾਤੀ"),
    },
    "punjabi": {
        "speech_code": "pa-IN",
        "label": "Punjabi",
        "native_name": "ਪੰਜਾਬੀ",
        "aliases": ("punjabi", "पंजाबी", "પંજાબી", "ਪੰਜਾਬੀ"),
    },
}

RESPONSES = {
    "english": {
        "ready": "Voice assistant ready. You can speak English, Hindi, Gujarati, or Punjabi. Say a language name to switch. Say stop to exit.",
        "language_changed": "I will speak {language}.",
        "voice_missing": "I can understand {language}, but a matching speech voice is not installed. Please add one in your system voice settings.",
        "goodbye": "Goodbye.",
        "not_heard": "Sorry, I did not catch that.",
        "service_unavailable": "Speech service is unavailable right now.",
        "hello_name": "Hello {name}! How are you?",
        "hello": "Hello! What is your name?",
        "nice_to_meet": "Nice to meet you, {name}! How are you?",
        "doing_name": "I'm doing great, {name}! How are you?",
        "doing": "I'm doing great! How are you?",
        "opening_google": "Opening Google.",
        "searching": "Searching for {query}.",
        "ask_search": "What should I search for?",
        "time": "The current time is {time}.",
        "world_time": "The current time in {place} is {time}.",
        "no_answer": "Sorry, I couldn't get an answer.",
    },
    "hindi": {
        "ready": "वॉइस असिस्टेंट तैयार है। भाषा चुनने के लिए अंग्रेज़ी, हिंदी, गुजराती या पंजाबी कहें। बाहर निकलने के लिए रुकें कहें।",
        "language_changed": "अब मैं {language} में बात करूंगा।",
        "voice_missing": "मैं {language} समझ सकता हूं, लेकिन इस भाषा की आवाज़ इंस्टॉल नहीं है। कृपया सिस्टम की वॉइस सेटिंग में इसे जोड़ें।",
        "goodbye": "अलविदा।",
        "not_heard": "माफ़ कीजिए, मैं समझ नहीं पाया।",
        "service_unavailable": "अभी वॉइस सेवा उपलब्ध नहीं है।",
        "hello_name": "नमस्ते {name}! आप कैसे हैं?",
        "hello": "नमस्ते! आपका नाम क्या है?",
        "nice_to_meet": "आपसे मिलकर अच्छा लगा, {name}! आप कैसे हैं?",
        "doing_name": "मैं अच्छा हूं, {name}! आप कैसे हैं?",
        "doing": "मैं अच्छा हूं! आप कैसे हैं?",
        "opening_google": "गूगल खोल रहा हूं।",
        "searching": "{query} खोज रहा हूं।",
        "ask_search": "मुझे क्या खोजना चाहिए?",
        "time": "अभी समय {time} है।",
        "world_time": "{place} में अभी समय {time} है।",
        "no_answer": "माफ़ कीजिए, मुझे जवाब नहीं मिला।",
    },
    "gujarati": {
        "ready": "વૉઇસ આસિસ્ટન્ટ તૈયાર છે. ભાષા પસંદ કરવા અંગ્રેજી, હિન્દી, ગુજરાતી અથવા પંજાબી કહો. બહાર નીકળવા બંધ કહો.",
        "language_changed": "હવે હું {language}માં વાત કરીશ.",
        "voice_missing": "હું {language} સમજી શકું છું, પરંતુ આ ભાષાનો અવાજ ઇન્સ્ટોલ નથી. કૃપા કરીને સિસ્ટમની વૉઇસ સેટિંગમાં તેને ઉમેરો.",
        "goodbye": "આવજો.",
        "not_heard": "માફ કરશો, હું સમજી શક્યો નહીં.",
        "service_unavailable": "હમણાં વૉઇસ સેવા ઉપલબ્ધ નથી.",
        "hello_name": "નમસ્તે {name}! તમે કેમ છો?",
        "hello": "નમસ્તે! તમારું નામ શું છે?",
        "nice_to_meet": "તમને મળીને આનંદ થયો, {name}! તમે કેમ છો?",
        "doing_name": "હું મજામાં છું, {name}! તમે કેમ છો?",
        "doing": "હું મજામાં છું! તમે કેમ છો?",
        "opening_google": "ગૂગલ ખોલું છું.",
        "searching": "{query} શોધી રહ્યો છું.",
        "ask_search": "મારે શું શોધવું?",
        "time": "અત્યારે સમય {time} છે.",
        "world_time": "{place}માં અત્યારે સમય {time} છે.",
        "no_answer": "માફ કરશો, મને જવાબ મળ્યો નહીં.",
    },
    "punjabi": {
        "ready": "ਵੌਇਸ ਅਸਿਸਟੈਂਟ ਤਿਆਰ ਹੈ। ਭਾਸ਼ਾ ਚੁਣਨ ਲਈ ਅੰਗਰੇਜ਼ੀ, ਹਿੰਦੀ, ਗੁਜਰਾਤੀ ਜਾਂ ਪੰਜਾਬੀ ਕਹੋ। ਬਾਹਰ ਜਾਣ ਲਈ ਰੁਕੋ ਕਹੋ।",
        "language_changed": "ਹੁਣ ਮੈਂ {language} ਵਿੱਚ ਗੱਲ ਕਰਾਂਗਾ।",
        "voice_missing": "ਮੈਂ {language} ਸਮਝ ਸਕਦਾ ਹਾਂ, ਪਰ ਇਸ ਭਾਸ਼ਾ ਦੀ ਆਵਾਜ਼ ਇੰਸਟਾਲ ਨਹੀਂ ਹੈ। ਕਿਰਪਾ ਕਰਕੇ ਸਿਸਟਮ ਦੀ ਵੌਇਸ ਸੈਟਿੰਗ ਵਿੱਚ ਇਸਨੂੰ ਸ਼ਾਮਲ ਕਰੋ।",
        "goodbye": "ਅਲਵਿਦਾ।",
        "not_heard": "ਮਾਫ਼ ਕਰਨਾ, ਮੈਂ ਸਮਝ ਨਹੀਂ ਸਕਿਆ।",
        "service_unavailable": "ਇਸ ਵੇਲੇ ਵੌਇਸ ਸੇਵਾ ਉਪਲਬਧ ਨਹੀਂ ਹੈ।",
        "hello_name": "ਸਤ ਸ੍ਰੀ ਅਕਾਲ {name}! ਤੁਸੀਂ ਕਿਵੇਂ ਹੋ?",
        "hello": "ਸਤ ਸ੍ਰੀ ਅਕਾਲ! ਤੁਹਾਡਾ ਨਾਮ ਕੀ ਹੈ?",
        "nice_to_meet": "ਤੁਹਾਨੂੰ ਮਿਲ ਕੇ ਚੰਗਾ ਲੱਗਿਆ, {name}! ਤੁਸੀਂ ਕਿਵੇਂ ਹੋ?",
        "doing_name": "ਮੈਂ ਵਧੀਆ ਹਾਂ, {name}! ਤੁਸੀਂ ਕਿਵੇਂ ਹੋ?",
        "doing": "ਮੈਂ ਵਧੀਆ ਹਾਂ! ਤੁਸੀਂ ਕਿਵੇਂ ਹੋ?",
        "opening_google": "ਗੂਗਲ ਖੋਲ੍ਹ ਰਿਹਾ ਹਾਂ।",
        "searching": "{query} ਲੱਭ ਰਿਹਾ ਹਾਂ।",
        "ask_search": "ਮੈਂ ਕੀ ਲੱਭਾਂ?",
        "time": "ਹੁਣ ਸਮਾਂ {time} ਹੈ।",
        "world_time": "{place} ਵਿੱਚ ਹੁਣ ਸਮਾਂ {time} ਹੈ।",
        "no_answer": "ਮਾਫ਼ ਕਰਨਾ, ਮੈਨੂੰ ਜਵਾਬ ਨਹੀਂ ਮਿਲਿਆ।",
    },
}

LANGUAGE_SWITCH_CUES = {
    "english": ("switch to", "speak", "language"),
    "hindi": ("भाषा बदलें", "भाषा बदलो", "बोलो"),
    "gujarati": ("ભાષા બદલો", "બોલો"),
    "punjabi": ("ਭਾਸ਼ਾ ਬਦਲੋ", "ਬੋਲੋ"),
}

current_language = "english"


def response_text(key: str, **values: str) -> str:
    return RESPONSES[current_language][key].format(**values)


def normalize_text(text: str) -> str:
    return " ".join(
        "".join(
            character
            if unicodedata.category(character)[0] in ("L", "N", "M")
            else " "
            for character in text.lower()
        ).split()
    )


def detect_language(text: str) -> str | None:
    normalized = normalize_text(text)
    transliterated_phrases = {
        "gujarati": ("केम छो", "केम छे", "तमे", "मने", "मारु नाम"),
        "punjabi": ("सत श्री अकाल", "तुसी", "की हाल"),
    }
    for language, phrases in transliterated_phrases.items():
        if any(phrase in normalized for phrase in phrases):
            return language

    for character in text:
        codepoint = ord(character)
        if 0x0900 <= codepoint <= 0x097F:
            return "hindi"
        if 0x0A00 <= codepoint <= 0x0A7F:
            return "punjabi"
        if 0x0A80 <= codepoint <= 0x0AFF:
            return "gujarati"

    romanized_patterns = {
        "hindi": (
            r"\bnamaste\b", r"\bnamaskar\b", r"\bmera\b", r"\bmeri\b",
            r"\bmujhe\b", r"\bkaise\b", r"\bkya\b", r"\bhai\b", r"\bhain\b",
            r"\bhoon\b", r"\bhu\b", r"\bbatao\b", r"\baap\b",
            r"\bkholiye\b", r"\bdekho\b", r"\bkhojo\b", r"\bsamay\b",
        ),
        "gujarati": (
            r"\bkem\b", r"\bchho\b", r"\bchhe\b", r"\bche\b", r"\bshu\b",
            r"\btame\b", r"\btamne\b", r"\bmane\b", r"\bmaru\b", r"\baapo\b",
            r"\bmajama\b", r"\bshodho\b", r"\bbatavo\b", r"\bketla\b",
            r"\bvage\b",
        ),
        "punjabi": (
            r"\bsat sri akal\b", r"\btusi\b", r"\btuhaanu\b", r"\bmenu\b",
            r"\bmainu\b", r"\bki haal\b", r"\bkiven\b", r"\bkida\b",
            r"\bchahida\b",
        ),
    }
    for language, patterns in romanized_patterns.items():
        if any(re.search(pattern, normalized) for pattern in patterns):
            return language
    english_patterns = (
        r"\b(hello|hi|hey|the|is|are|what|when|where|why|how|you|your|my|name|time|now|date|open|search|stop|exit|quit|please|can|could|would|tell|good|morning|thanks)\b",
    )
    if any(re.search(pattern, normalized) for pattern in english_patterns):
        return "english"
    return None


def find_language(command: str) -> str | None:
    normalized = normalize_text(command)
    if not normalized:
        return None

    for language, settings in LANGUAGES.items():
        for alias in settings["aliases"]:
            normalized_alias = normalize_text(alias)
            if normalized == normalized_alias:
                return language
            if normalized_alias in normalized and any(
                cue in normalized for cue in LANGUAGE_SWITCH_CUES[current_language]
            ):
                return language
    return None


def select_voice(language: str) -> bool:
    language_code = LANGUAGES[language]["speech_code"].split("-", 1)[0]
    for voice in engine.getProperty("voices"):
        voice_languages = [
            item.decode("utf-8", errors="ignore") if isinstance(item, bytes) else str(item)
            for item in voice.languages
        ]
        metadata = " ".join([str(voice.name), *voice_languages]).lower()
        if re.search(r"(?<![a-z])" + re.escape(language_code) + r"(?![a-z])", metadata):
            engine.setProperty("voice", voice.id)
            return True
    return False


def speak(text: str) -> None:
    try:
        print(f"Assistant: {text}")
    except UnicodeEncodeError:
        print(f"Assistant: {text}".encode("ascii", errors="backslashreplace").decode("ascii"))
    engine.say(text)
    engine.runAndWait()


def listen(timeout: int = 5, phrase_time_limit: int = 8) -> str:
    global current_language

    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.8)
        print("Listening...")
        try:
            audio = recognizer.listen(
                source, timeout=timeout, phrase_time_limit=phrase_time_limit
            )
        except sr.WaitTimeoutError:
            return ""

    try:
        command = recognizer.recognize_google(
            audio, language=LANGUAGES[current_language]["speech_code"]
        )
        detected_language = detect_language(command)
        if detected_language and detected_language != current_language and command.isascii():
            try:
                command = recognizer.recognize_google(
                    audio,
                    language=LANGUAGES[detected_language]["speech_code"],
                )
            except sr.UnknownValueError:
                pass
        detected_language = detect_language(command)
        if detected_language and detected_language != current_language:
            current_language = detected_language
            select_voice(current_language)
        try:
            print(f"You: {command}")
        except UnicodeEncodeError:
            print(f"You: {command}".encode("ascii", errors="backslashreplace").decode("ascii"))
        return command
    except sr.UnknownValueError:
        speak(response_text("not_heard"))
        return ""
    except sr.RequestError:
        speak(response_text("service_unavailable"))
        return ""

TIMEZONES = {
    "dubai": "Asia/Dubai",
    "uae": "Asia/Dubai",
    "india": "Asia/Kolkata",
    "भारत": "Asia/Kolkata",
    "ભારત": "Asia/Kolkata",
    "ਭਾਰਤ": "Asia/Kolkata",
    "mumbai": "Asia/Kolkata",
    "मुंबई": "Asia/Kolkata",
    "મુંબઈ": "Asia/Kolkata",
    "ਮੁੰਬਈ": "Asia/Kolkata",
    "delhi": "Asia/Kolkata",
    "दिल्ली": "Asia/Kolkata",
    "દિલ્હી": "Asia/Kolkata",
    "ਦਿੱਲੀ": "Asia/Kolkata",
    "america": "America/New_York",
    "usa": "America/New_York",
    "u s a": "America/New_York",
    "united states": "America/New_York",
    "washington": "America/New_York",
    "boston": "America/New_York",
    "miami": "America/New_York",
    "atlanta": "America/New_York",
    "new york": "America/New_York",
    "los angeles": "America/Los_Angeles",
    "san francisco": "America/Los_Angeles",
    "seattle": "America/Los_Angeles",
    "chicago": "America/Chicago",
    "dallas": "America/Chicago",
    "houston": "America/Chicago",
    "denver": "America/Denver",
    "phoenix": "America/Phoenix",
    "las vegas": "America/Los_Angeles",
    "london": "Europe/London",
    "tokyo": "Asia/Tokyo",
    "sydney": "Australia/Sydney",
}


def get_world_time(command: str) -> str | None:
    cmd = command.lower()
    for place, tz_name in TIMEZONES.items():
        if place in cmd:
            current = datetime.now(ZoneInfo(tz_name)).strftime("%I:%M %p")
            return f"The current time in {place.title()} is {current}."
    return None
current_user = ""


def extract_name(command: str) -> str:
    normalized_command = normalize_text(command)
    greeting_phrases = {
        "english": ("hello", "hi", "hey"),
        "hindi": ("नमस्ते", "नमस्कार", "हेलो", "namaste", "namaskar"),
        "gujarati": ("નમસ્તે",),
        "punjabi": ("ਸਤ ਸ੍ਰੀ ਅਕਾਲ", "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ", "ਹੈਲੋ", "sat sri akal"),
    }
    for greeting in greeting_phrases[current_language]:
        normalized_greeting = normalize_text(greeting)
        if normalized_command == normalized_greeting:
            return ""
        if normalized_command.startswith(normalized_greeting + " "):
            command = command[len(greeting):].strip()
            break
    cmd = command.lower()
    triggers = {
        "english": ("my name is ", "i am ", "i'm ", "this is "),
        "hindi": ("मेरा नाम ", "मैं हूं ", "मैं हूँ ", "mera naam ", "main hoon ", "main hun "),
        "gujarati": ("મારું નામ ", "હું છું ", "maru naam ", "hu chhu "),
        "punjabi": ("ਮੇਰਾ ਨਾਮ ", "ਮੈਂ ਹਾਂ ", "mera naam ", "main haan "),
    }
    for trigger in triggers[current_language]:
        if trigger in cmd:
            after = cmd.split(trigger, 1)[1].strip()
            return after.split()[0].title() if after else ""

    words = [
        word for word in command.split()
        if normalize_text(word) not in ("hello", "hi", "hey", "assistant", "there")
    ]
    return words[0].title() if words else ""


def contains_any(command: str, phrases: tuple[str, ...]) -> bool:
    return any(phrase in command for phrase in phrases)


ACTION_PHRASES = {
    "time": (
        "time", "now", "date", "clock",
        "समय", "अभी", "तारीख", "घड़ी", "कितने बजे", "samay", "waqt",
        "time batao",
        "સમય", "હમણાં", "તારીખ", "ઘડિયાળ", "કેટલા વાગ્યા", "ketla vage",
        "ketla vagya", "સમય કહો", "સમય જણાવો",
        "ਸਮਾਂ", "ਹੁਣ", "ਤਾਰੀਖ", "ਘੜੀ", "sama", "time daso",
    ),
    "open_google": (
        "open google", "गूगल खोलो", "गूगल खोलें", "google kholo",
        "ગૂગલ ખોલો", "ગુગલ ખોલો",
        "ਗੂਗਲ ਖੋਲ੍ਹੋ",
    ),
    "search": (
        "search for", "search", "खोजो", "खोजें", "सर्च", "khojo",
        "શોધો", "સર્ચ", "shodho", "શોધી આપો",
        "ਖੋਜੋ", "ਸਰਚ",
    ),
}


def switch_language(language: str) -> None:
    global current_language
    current_language = language
    voice_available = select_voice(language)
    native_name = LANGUAGES[language]["native_name"]
    speak(response_text("language_changed", language=native_name))
    if not voice_available:
        speak(response_text("voice_missing", language=native_name))


def handle_command(command: str) -> bool:
    global current_user, current_language

    if not command:
        return True
    command = command.lower()

    detected_language = detect_language(command)
    if detected_language:
        current_language = detected_language
        select_voice(current_language)

    language = find_language(command)
    if language:
        switch_language(language)
        return True

    stop_phrases = {
        "english": ("stop", "exit", "quit"),
        "hindi": ("रुको", "रुक जाओ", "बंद करो", "स्टॉप", "बाहर निकलो"),
        "gujarati": ("રોકો", "રુકો", "બંધ કરો", "સ્ટોપ", "અટકો", "બહાર નીકળો"),
        "punjabi": ("ਰੁਕੋ", "ਬੰਦ ਕਰੋ", "ਸਟਾਪ", "ਸਟੌਪ", "ਬਾਹਰ ਜਾਓ"),
    }
    all_stop_phrases = tuple(
        phrase for phrases in stop_phrases.values() for phrase in phrases
    )
    if contains_any(command, all_stop_phrases):
        speak(response_text("goodbye"))
        return False

    greetings = {
        "english": ("hello", "hi", "hey"),
        "hindi": ("नमस्ते", "नमस्कार", "हेलो", "namaste", "namaskar"),
        "gujarati": ("નમસ્તે",),
        "punjabi": ("ਸਤ ਸ੍ਰੀ ਅਕਾਲ", "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ", "ਹੈਲੋ", "sat sri akal"),
    }
    if contains_any(command, greetings[current_language]):
        spoken_name = extract_name(command)
        if spoken_name:
            current_user = spoken_name
        if current_user:
            speak(response_text("hello_name", name=current_user))
        else:
            speak(response_text("hello"))
        return True

    name_triggers = {
        "english": ("my name is", "i am", "i'm"),
        "hindi": ("मेरा नाम", "मैं हूं", "मैं हूँ", "mera naam", "main hoon", "main hun"),
        "gujarati": ("મારું નામ", "હું છું", "maru naam", "hu chhu"),
        "punjabi": ("ਮੇਰਾ નામ", "ਮੈਂ ਹਾਂ", "mera naam", "main haan"),
    }
    if contains_any(command, name_triggers[current_language]):
        spoken_name = extract_name(command)
        if spoken_name:
            current_user = spoken_name
            speak(response_text("nice_to_meet", name=current_user))
        return True

    how_are_you = {
        "english": ("how are you",),
        "hindi": ("आप कैसे हैं", "तुम कैसे हो", "kaise ho", "aap kaise ho"),
        "gujarati": ("તમે કેમ છો", "કેեմ છો", "kem chho", "kem cho", "kem chhe", "केम छो", "केम छे"),
        "punjabi": ("ਤੁਸੀਂ ਕਿਵੇਂ ਹੋ", "ਤੂੰ ਕਿਵੇਂ ਹੈਂ", "ki haal", "tusi kiven ho", "tusi kida"),
    }
    if contains_any(command, how_are_you[current_language]):
        if current_user:
            speak(response_text("doing_name", name=current_user))
        else:
            speak(response_text("doing"))
        return True

    if contains_any(command, ACTION_PHRASES["time"]):
        world_time = get_world_time(command)
        if world_time:
            time_details = world_time.removeprefix("The current time in ").removesuffix(".")
            place, time = time_details.rsplit(" is ", 1)
            speak(response_text("world_time", place=place, time=time))
        else:
            now = datetime.now().strftime("%I:%M %p")
            speak(response_text("time", time=now))

    elif contains_any(command, ACTION_PHRASES["open_google"]):
        speak(response_text("opening_google"))
        webbrowser.open("https://www.google.com")
    elif contains_any(command, ACTION_PHRASES["search"]):
        search_term = next(
            phrase
            for phrase in sorted(ACTION_PHRASES["search"], key=len, reverse=True)
            if phrase in command
        )
        query = command.replace(search_term, "", 1).strip()
        if query:
            speak(response_text("searching", query=query))
            webbrowser.open(f"https://www.google.com/search?q={quote_plus(query)}")
        else:
            speak(response_text("ask_search"))
    else:
        if detected_language:
            prompt = (
                f"The user's language is {LANGUAGES[detected_language]['label']}. "
                "The speech transcript may use Latin transliteration. Answer "
                "concisely in that language using plain text suitable for "
                f"text-to-speech: {command}"
            )
        else:
            prompt = (
                "Identify the language the user is speaking and answer "
                "concisely in that same language. The speech transcript may "
                "use Latin transliteration. Use plain text suitable for "
                f"text-to-speech: {command}"
            )
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
        )
        speak(response.text or response_text("no_answer"))
    return True


def main() -> None:
    select_voice(current_language)
    speak(response_text("ready"))
    running = True
    while running:
        command = listen()
        running = handle_command(command)


if __name__ == "__main__":
    main()