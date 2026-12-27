import io

import requests
import streamlit as st
from gtts import gTTS

LANGUAGES = {
    "English": "en", "Hindi": "hi", "Marathi": "mr", "Spanish": "es",
    "French": "fr", "German": "de", "Japanese": "ja", "Chinese": "zh-CN",
}


def translate(text, source, target):
    """Translate text with the free MyMemory API."""
    response = requests.get(
        "https://api.mymemory.translated.net/get",
        params={"q": text, "langpair": f"{source}|{target}"},
        timeout=15,
    )
    response.raise_for_status()
    data = response.json()
    if int(data["responseStatus"]) != 200:
        raise ValueError(data.get("responseDetails", "Translation failed"))
    return data["responseData"]["translatedText"]


st.set_page_config(page_title="Language Translation Tool")
st.title("Language Translation Tool")

left, right = st.columns(2)
source = left.selectbox("From", list(LANGUAGES), index=0)
target = right.selectbox("To", list(LANGUAGES), index=1)
text = st.text_area("Text to translate", height=150)

if st.button("Translate", type="primary"):
    st.session_state.pop("result", None)
    if not text.strip():
        st.warning("Enter some text to translate.")
    elif source == target:
        st.warning("Choose two different languages.")
    elif len(text.encode("utf-8")) > 500:
        st.warning("The text is too long. Shorten it and try again.")
    else:
        try:
            result = translate(text, LANGUAGES[source], LANGUAGES[target])
            st.session_state["result"] = (result, target)
        except (requests.RequestException, ValueError, KeyError) as error:
            st.error(f"Could not translate: {error}")

if "result" in st.session_state:
    result, language = st.session_state["result"]
    st.subheader(f"Translation in {language}")
    st.code(result, language=None, wrap_lines=True)  # has a built-in copy button

    if st.button("Listen"):
        try:
            audio = io.BytesIO()
            gTTS(result, lang=LANGUAGES[language]).write_to_fp(audio)
            st.audio(audio.getvalue(), format="audio/mp3")
        except Exception as error:
            st.error(f"Could not create audio: {error}")
