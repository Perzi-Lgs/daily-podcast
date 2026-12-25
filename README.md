# Daily podcast

`podcast.py` turns your day into a short spoken episode that you can listen to on the way to work. Claude Code (`claude -p`) gathers the news from your tools and writes the script. A text-to-speech model on your computer voices it. On a Mac, it can use your own voice if you record a clip.

The repository ships segments for Slack, Jira, Confluence, Gerrit reviews, Datadog alerts, tech news, and stock prices. Each segment is one Markdown file, so you can add your own.

## Requirements

- macOS on Apple silicon, or Windows 10 or 11 with the extra steps in [Windows setup](#windows-setup).
- [uv](https://docs.astral.sh/uv/). It installs Python 3.12 and the pinned dependencies from `podcast.py.lock` on the first run.
- [Claude Code](https://docs.anthropic.com/en/docs/claude-code), logged in. Each segment calls `claude -p` with its own read-only tools, so connect the MCP servers that your segments use.

## Quick start

1. Clone the repository and create your profile:

	```sh
	git clone https://github.com/Perzi-Lgs/daily-podcast.git
	cd daily-podcast
	uv run podcast.py init
	```

	`init` writes `profile.yaml` and `.private-words` from the examples. It never overwrites a file that exists.
2. Edit `profile.yaml`: your name, role, and language (`en` or `fr`), the settings of each segment, and the modes.
3. Make a first episode with the `news` mode. It needs only web access:

	```sh
	uv run podcast.py run --mode news
	```

	The first run downloads the Kokoro voice (350 MB) into `models/`. The episode is in `episodes/<date>-news/episode.m4a`.

## Windows setup

On Windows, the voice stage encodes audio with ffmpeg and only the `kokoro` engine runs. `qwen3_clone` needs MLX on Apple silicon, and `say` is a macOS command. The `publish` stage copies the episode but shows no notification. Run these commands in PowerShell:

1. Install uv, Git for Windows, and ffmpeg. Claude Code uses Git Bash on Windows, and the ffmpeg package includes `ffprobe`, which the voice stage uses to measure the episode:

	```powershell
	winget install --id astral-sh.uv -e
	winget install --id Git.Git -e
	winget install --id Gyan.FFmpeg -e
	```

2. Install Claude Code, then run `claude` once to log in:

	```powershell
	irm https://claude.ai/install.ps1 | iex
	```

3. Turn on Python's UTF-8 mode. Without it, Python reads the prompts and scripts in the Windows code page and garbles accented letters, so `podcast.py` refuses to start:

	```powershell
	setx PYTHONUTF8 1
	```

4. Open a new terminal so that the new `PATH` and `PYTHONUTF8` apply, then follow [Quick start](#quick-start). The example profile already uses `kokoro`.

On Windows, a few other settings change:

- `publish.dir` can be a OneDrive folder, such as `~/OneDrive/Podcasts`, to get each episode on your phone.
- The `gerrit` segment runs `python3`, which on Windows can open the Microsoft Store. Set `collect: [uv, run, gerrit.py]` in `segments/gerrit.md`. Windows includes the OpenSSH client that the segment needs.
- Run `scripts/check-private.sh` from Git Bash.

To run every day at 10:00, register a scheduled task from the project folder. With `-StartWhenAvailable`, a run missed while the PC was asleep or off starts at the next opportunity. The task runs only while you are logged in, and logs to `podcast.log`:

```powershell
$action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c uv run podcast.py run --mode work >> podcast.log 2>&1" -WorkingDirectory $PWD
$trigger = New-ScheduledTaskTrigger -Daily -At 10:00
Register-ScheduledTask -TaskName "daily-podcast" -Action $action -Trigger $trigger -Settings (New-ScheduledTaskSettingsSet -StartWhenAvailable)
```

To remove it, run `Unregister-ScheduledTask -TaskName daily-podcast`.

## How a run works

A run has four stages: `gather`, `script`, `voice`, and `publish`. `run` chains them, and you can run one stage at a time:

```sh
uv run podcast.py run --mode work
uv run podcast.py script --mode work --force
uv run podcast.py run --mode full --segments slack,tech --date 2026-12-24
```

Each run writes `episodes/<date>-<mode>/`:

- `window.json` is the lookback window. It starts where the previous episode of the same mode ended, else 24 hours back, and covers at most 7 days.
- `briefs/<segment>.md` holds one factual brief per segment, with source links.
- `script.md` is the spoken script. It skips news that the previous script of the same mode covered, and presents follow-ups as updates.
- `spoken.txt` is the text that the TTS engine received, after [respelling](#fix-a-mispronounced-word).
- `episode.m4a` is the audio. The `publish` stage copies it to `publish.dir` and shows a macOS notification.

A stage skips its work when its output exists and is newer than its inputs. Pass `--force` to redo it. Each stage writes a hidden temp file and renames it into place, so a crashed run never leaves a partial output.

A failed segment writes no brief, and the other segments continue. The next run retries only the missing briefs. A segment fails when one of its tools is not connected in Claude Code, when it makes no tool call, or when all of its tool calls fail.

## Profile

- `listener` describes you to the prompts. `listener.language` is `en` or `fr`. It sets the language of the briefs, the script, the number respelling, and the default voice.
- `target_minutes` sets the episode length. The script stage turns it into a word budget with the pace of the engine.
- `tts` picks the voice engine and its voice. See [Voices](#voices).
- `publish.dir` is optional. Set it to an iCloud Drive folder to get each episode on your phone.
- `segments.<id>` holds the settings of one segment, such as Slack channels, Jira projects, or Datadog services. Each segment receives only its own block. Company names, hosts, channels, and projects belong here, never in a segment file.
- `lexicon` is optional. It holds your own respellings, such as internal project keys. See [Fix a mispronounced word](#fix-a-mispronounced-word).
- `modes` maps a mode name to its ordered list of segments. The example has `work`, `news`, and `full`.

## Segments

Each file in `segments/` is one segment. These segments ship as examples:

| Segment | Source | Needs | Settings |
| --- | --- | --- | --- |
| `slack` | Mentions, direct messages, your threads, and channels | Slack plugin | `channels` |
| `company` | Announcement channels and Confluence blog posts | Slack and Atlassian plugins | `slack_channels`, `confluence_spaces` |
| `jira` | Your tickets and the open sprint of your projects | Atlassian plugin | `projects`, `exclude_projects` |
| `gerrit` | Your open, merged, and to-review changes | SSH access to Gerrit | `user`, `host`, `port` |
| `alerts` | Firing Datadog monitors and live incidents | Datadog plugin | `services` |
| `tech` | Google News and Hacker News | Web access | `subjects` |
| `stocks` | Yahoo Finance closes and the news behind big moves | Web access | `tickers` |

The tool names in the segment files are those of the Slack, Atlassian, and Datadog plugins from the official Claude Code plugin marketplace. If you use other MCP servers, change the `tools` list of the segment to their tool names. When a tool is missing, the error names its server and its connection status. For `gerrit`, check that `ssh -p 29418 <user>@<host> gerrit version` works without a password prompt. To add Gmail and Google Calendar, follow [docs/gmail-calendar.md](docs/gmail-calendar.md).

### Add a segment

Add `segments/<id>.md` with a frontmatter `title` and the gathering instructions as the body. Then add the id to a mode. Give the segment one of two kinds:

- `tools` lists the read-only tools that `claude -p` may call. `podcast.py` refuses to load a segment whose tools can write, such as `slack_send_message`.
- `collect` is a local command that runs in `segments/` with a 60-second timeout. `claude -p` turns its output into the brief, with no tools. The command reads `PODCAST_SINCE`, `PODCAST_UNTIL`, `PODCAST_LOOKBACK_HOURS`, and its settings as JSON in `PODCAST_SETTINGS`. The `gerrit` segment uses `collect` to run read-only `gerrit query` calls over SSH.

Set `omit_when_empty: true` to leave a segment out of the script when it has nothing to report. The `alerts` segment uses it.

## Change the style of the show

`prompts/script.md` holds the style instructions of the script stage: the cold open, the order of the stories, the tone, and the rules for the ear. It has French and English examples of the register. Edit it, then rerun `uv run podcast.py script --mode work --force`. The code adds the listener, the date, the length, the briefs, and the previous script around it.

## Voices

`tts.engine` picks one of three engines. Each engine reads its own voice settings:

| Engine | Voice settings | Words per minute | Time to render a 6-minute episode |
| --- | --- | --- | --- |
| `qwen3_clone` | `tts.reference` and `tts.reference_text`, both required | 185 | 5.2 minutes |
| `kokoro` | `tts.voice`, optional | 183 | 1.2 minutes |
| `say` | `tts.voice`, optional | 167 | 5 seconds |

- `qwen3_clone` is Qwen3-TTS 1.7B Base on the Metal GPU through `mlx-audio`. It speaks in the voice of your reference clip. On first use, it downloads the weights (4.5 GB) from [mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16](https://huggingface.co/mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16) at a pinned revision into `models/`. After that, it loads them with `HF_HUB_OFFLINE=1` and never calls the network.
- `kokoro` is Kokoro-82M through `kokoro-onnx`, the fast default. Its voices start with their language: `af_heart` is American English and `ff_siwis` is French.
- `say` is the macOS built-in voice.

`qwen3_clone` and `say` run only on macOS. On Windows, use `kokoro`.

Paths in `tts` are relative to the project folder. Switching `tts.engine` keeps the other settings, so the fallback is a one-line change.

The numbers come from one 1122-word French script on an M3 Pro with 36 GB. The pace is the word count of `script.md` divided by the length of `episode.m4a`, pauses included. The voice stage prints the pace after each episode. When a draft runs more than 10% over its word budget, the script stage asks Claude once to cut it.

### Use your own voice

Clone only your own voice, or the voice of a person who agreed to it. The `qwen3_clone` engine copies a voice from a short reference clip and the exact words spoken in it.

1. Record about 30 seconds of yourself in a quiet room, for example with Voice Memos. Read a short briefing in your normal speaking voice, with a few tech terms and a question. Start to talk right away, and stop the recording when you finish.
2. Prepare the clip. `prepare_voice.py` converts it to 24 kHz mono WAV, trims the silence at both ends, and sets the peak to -3 dBFS:

	```sh
	uv run prepare_voice.py ~/Downloads/me.m4a voices/me.wav
	```

	It prints the length, the speech level above the noise floor, and the number of clipped samples. If any samples clipped, record again.
3. Write the exact words of the clip to `voices/me.txt`, punctuation included. The engine pairs each sound of the clip with this text, so the text must match word for word.
4. Set the engine in `profile.yaml`:

	```yaml
	tts:
	  engine: qwen3_clone
	  reference: voices/me.wav
	  reference_text: voices/me.txt
	```

`podcast.py` refuses to start when the clip or the transcript is missing. To keep several voices, store each clip and its transcript in `voices/`, and point `tts.reference` and `tts.reference_text` at the pair you want.

## Fix a mispronounced word

Before TTS, the voice stage rewrites the script into the words that the engine should say, and saves the result as `spoken.txt`:

- A ticket key becomes its project key and its number in words. A four-digit number is read in two pairs, so `ACME-1234` becomes `ACME twelve thirty-four`.
- Each lexicon term becomes its respelling. A term matches as a whole word, ignoring case.
- Numbers become words in the listener language, with percentages, decimals, versions, ordinals, and `+2` or `-1` votes. In French, times such as `10h30` become words too.

The respelling applies only to the audio, so `script.md` stays readable.

`lexicon.yaml` holds shared respellings per language. Put your own terms under `lexicon` in `profile.yaml`, spelled the way a reader of your language would say them. Your terms override the shared ones:

```yaml
lexicon:
  ACME: Ack-mee
```

Then rerun `uv run podcast.py voice --mode work --force`.

## Run every day at 10:00

On Windows, see [Windows setup](#windows-setup). On macOS, the template runs `run --mode work`. To play another mode, edit the template before you install it. If the Mac is asleep at 10:00, launchd runs the job once on wake. To install it:

```sh
sed "s|__PROJECT_DIR__|$PWD|g; s|__HOME__|$HOME|g" launchd/daily-podcast.plist.template > ~/Library/LaunchAgents/local.daily-podcast.plist
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/local.daily-podcast.plist
```

The job runs only while you are logged in, and logs to `podcast.log`. To remove it, run `launchctl bootout gui/$(id -u)/local.daily-podcast`.

## Privacy

Episodes contain your private messages, and `voices/` holds your voice. These files stay on your Mac, and version control ignores them: `profile.yaml`, `.private-words`, `episodes/`, `voices/`, `models/`, logs, and audio files. All TTS engines run on the Mac.

The gather and script stages send your data to Claude through Claude Code, and each MCP tool call goes to the service behind it. The gather prompt tells Claude never to put your name, email, or company details in a web search query.

### Check a fork before you push

If you publish your own fork, list your private terms in `.private-words`, one per line: your name, your employer, internal hosts, project keys, service names, and colleagues. Then run the check before every push:

```sh
scripts/check-private.sh
```

The check reads every commit that a push could send and that is not already on a remote. With jj, that is `::(@ | bookmarks()) ~ ::remote_bookmarks()`. With git, that is `HEAD` and every local branch, minus commits already on a remote. A commit that is already public is skipped, because checking it again cannot unpublish it. The check fails when a commit tracks a file that `.gitignore` ignores, or when a private term appears in a tracked file, a file name, a commit message, or a commit author.

To run the check on every push, install it once:

- With git, link it as a pre-push hook: `ln -s ../../scripts/check-private.sh .git/hooks/pre-push`.
- With jj, add a `push` alias, then push with `jj push --bookmark main`:

	```sh
	jj config set --repo aliases.push '["util", "exec", "--", "bash", "-c", "\"$(jj root)/scripts/check-private.sh\" && jj git push \"$@\"", "jj-push"]'
	```

## License

The code is under the [MIT license](LICENSE). The model weights are not part of this repository. `podcast.py` downloads them on first use, and each model has its own license: Qwen3-TTS is Apache-2.0, and Kokoro-82M is Apache-2.0.
