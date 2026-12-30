# yt-notes

Turn YouTube videos into study notes, quizzes and Anki cards with a language model that runs on your own computer.

It is one Python script. It works with Ollama, LM Studio, llama.cpp and other servers that offer an OpenAI-style API. No account or API key is needed.

Modelled on [NoteWise](https://github.com/whoisjayd/notewise) by Jaydeep Solanki. See [Credits](#credits).

## Set up

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Start your model server. For Ollama that is usually already running. In LM Studio, start the local server and load the model with at least 16,000 tokens of context.
3. Check that your models are found:

   ```bash
   ./yt_notes.py --models
   ```

If `./yt_notes.py` does not start, use `uv run --locked --script yt_notes.py` in its place.

## Use

```bash
./yt_notes.py "VIDEO_URL" --model MODEL_NAME
./yt_notes.py "VIDEO_URL" --model MODEL_NAME --quiz
./yt_notes.py "PLAYLIST_URL" --model MODEL_NAME --limit 5
```

Each video gets a folder inside `notes/`:

| File | Contents |
| --- | --- |
| `notes.md` | Synopsis, takeaways, key terms, the notes, and a self-test |
| `transcript.md` | The full transcript with timestamps |
| `quiz.md` | Multiple-choice questions, answers at the end (`--quiz`) |
| `anki.txt` | The quiz as cards. In Anki, use File > Import (`--quiz`) |
| `work/` | Saved progress |

If a run stops, enter the same command again. It continues with the first missing part.

| Option | Effect |
| --- | --- |
| `--quiz` | Also write a quiz and Anki cards |
| `--transcript-only` | Save the transcript and stop. Needs no model |
| `--lang es` | Language of the captions and notes. Default: `en` |
| `--context 8192` | Smaller context for less memory. Default: 16384 |
| `--server URL` | Model server at another address on your private network |
| `--redo` | Write the notes again from the saved captions. The old notes are kept as `notes.md.bak` |
| `--usage` | Show how much was asked of YouTube, and stop |
| `--per-hour 10` | Look up more (or fewer) videos in an hour. Default: 5. The daily limit is 3 times this |
| `--claude` | Use Claude Code instead of a local model. **Sends the transcript to Anthropic** |

`--context` is applied for you with Ollama. Other servers fix the context when they load a model, so set it there and pass the same number here.

## YouTube rate limits

YouTube publishes no limits, and captions seem to have a much lower one than videos. The [yt-dlp maintainers estimate](https://github.com/yt-dlp/yt-dlp/wiki/Extractors) about 300 videos an hour without an account. For captions, people with home connections report far less:

- [16 to 18 caption downloads](https://www.socialkit.dev/blog/how-to-build-youtube-transcript-scraper-python) in 6 to 7 minutes, then a block of 17 to 27 hours
- [about 20 requests](https://dev.to/bernardohsousa/why-youtube-transcript-api-gets-blocked-on-your-server-and-3-ways-to-fix-it-572m) in one afternoon
- [a few dozen requests](https://getyoutubetranscript.com/blog/youtube-transcript-api-errors-explained) in under an hour, then a block of about 25 minutes

All three sites sell or promote transcript services, so they gain from making limits look strict. The defaults stay below these reports anyway. They are a cautious guess, not a guarantee.

- **Check first.** Before every lookup, the script checks its history from earlier runs. It allows 5 videos an hour and 15 a day, 10 to 20 seconds apart. It waits up to an hour for a free slot. If the wait would be longer, it stops and tells you when to continue.
- **Learn from blocks.** After a block it pauses for 1 hour, then 2, 4 and so on up to 24, until YouTube answers again. The hourly limit drops to half of what led to the block and grows back by 2 a day.
- **Ask less.** A video normally takes about 3 requests. Captions are saved, so continuing, `--quiz` and `--redo` ask YouTube nothing. Machine-translated captions, which YouTube limits most, are never requested.

`--usage` shows the history, including the busiest hour that worked. The history is kept in `~/.local/state/yt-notes/youtube.json` for 30 days. It holds times, request counts and results, but no video names or links. If you were blocked on another network, such as a VPN, delete that file.

Only this script is counted. Watching YouTube and other download tools on the same connection are not.

## Safety

Captions are written by strangers and can contain text aimed at a language model. The design assumes that the model can be fooled:

- **The model has no tools.** It receives text and returns text. It cannot open files, run commands or go online. The script does all of that.
- **Its output is made harmless.** Links, images and HTML are broken before anything is saved. The only links in the notes are timestamps that the script builds itself.
- **Text stays local.** Model servers must be on this computer or a private network address. Ollama models that run on Ollama's servers are refused. Proxies and redirects are ignored.
- **Little is trusted around it.** Dependencies are locked to exact versions and hashes. YouTube's JavaScript is not run, and yt-dlp plugins are not loaded. Nothing is installed into other programs.
- **Files stay in one place.** Notes go into the output folder, readable only by you, and symbolic links there are not written through. The only other file is the usage history described above.

What it cannot do:

- Hostile captions can still make the notes wrong or misleading.
- The script cannot see whether a server on your network passes text on to someone else.
- YouTube sees which videos you request.

## Limits

- Notes are not fact-checked. Automatic captions often get names and numbers wrong, and small models add mistakes of their own.
- A transcript is only as complete as YouTube's captions. The script compares them with the length of the video and reports gaps of 2 minutes or more, on screen and at the top of the files. A gap can be music or silence. If human-made captions leave out much of the video, fuller automatic ones are used. Shorter gaps and misheard words are not detected.
- Videos without captions do not work. No audio is downloaded or transcribed.
- YouTube blocks many servers and VPNs. Run it from a home connection.
- Notes are saved as Markdown only.

## Update

YouTube changes often, and old versions of yt-dlp stop working. Change the version numbers at the top of `yt_notes.py` and `tests/test_yt_notes.py`, then run:

```bash
uv lock --script yt_notes.py
uv run --script tests/test_yt_notes.py
```

Releases younger than 7 days are ignored, because hijacked packages are usually caught within days.

## Credits

yt-notes follows the approach of [NoteWise](https://github.com/whoisjayd/notewise) by Jaydeep Solanki (Apache-2.0) and was written after reading its source. The code and prompts here are new. The two projects are not affiliated. [NOTICE](NOTICE) has the details.

NoteWise does more: it runs inside coding agents, checks facts on the web and exports to HTML, PDF and Word.

Captions come from [yt-dlp](https://github.com/yt-dlp/yt-dlp) and [youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api).

## License

[Apache License 2.0](LICENSE)
