from cyberhermes.adapters.youtube.transcript import fetch_transcript


class _Snippet:
    def __init__(self, text: str):
        self.text = text


class _FetchedTranscript:
    language_code = "zh-Hans"

    def __iter__(self):
        return iter([_Snippet("第一行"), _Snippet("第二行")])


class _GeneratedTranscript:
    language_code = "en"

    def __iter__(self):
        return iter([_Snippet("generated line")])


class _GeneratedFinder:
    def find_generated_transcript(self, _languages):
        class _Wrapper:
            def fetch(self, preserve_formatting=False):
                _ = preserve_formatting
                return _GeneratedTranscript()

        return _Wrapper()


class _FakeApi:
    last_languages = None

    def fetch(self, _video_id: str, languages, preserve_formatting=False):
        _ = preserve_formatting
        _FakeApi.last_languages = list(languages)
        return _FetchedTranscript()


class _FakeApiGeneratedFallback:
    def fetch(self, _video_id: str, languages, preserve_formatting=False):
        _ = (languages, preserve_formatting)
        raise RuntimeError("missing regular transcript")

    def list(self, _video_id: str):
        return _GeneratedFinder()


def test_fetch_transcript_prefers_configured_languages(monkeypatch):
    monkeypatch.setattr(
        "cyberhermes.adapters.youtube.transcript.YouTubeTranscriptApi",
        _FakeApi,
    )

    text_and_lang = fetch_transcript("video123", ["zh-Hans", "en"])
    assert text_and_lang == ("第一行\n第二行", "zh-Hans")
    assert _FakeApi.last_languages == ["zh-Hans", "en"]


def test_fetch_transcript_generated_fallback(monkeypatch):
    monkeypatch.setattr(
        "cyberhermes.adapters.youtube.transcript.YouTubeTranscriptApi",
        _FakeApiGeneratedFallback,
    )

    text_and_lang = fetch_transcript("video123", ["zh-Hans", "en"])
    assert text_and_lang == ("generated line", "en")
