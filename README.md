# Shout Outs (FPP plugin)

Type a shout-out ("Merry Christmas to the Johnson family, all the way from Ohio!"). It plays in the next gap between songs, read aloud by an ElevenLabs voice, while your singing trees, pumpkins or other faces mouth the words.

```
you type it ──► ElevenLabs voice + when each letter is spoken
            ──► mouth shapes ──► a short FPP sequence for your faces
            ──► "Insert Playlist After Current": plays when the song ends, then the show carries on
```

Nothing about one particular show is built in. On the plugin's page you choose which models are faces, which face definition each uses (from your xLights layout), the colours, which playlists get shout-outs, how often, and what the rest of the yard does meanwhile.

Everything is on one page in FPP: **Status/Control → Shout Outs**.

## What you need

- **FPP 7 or newer** (built and tested against 9.5) with internet access, so it can reach ElevenLabs.
- **An ElevenLabs account and API key** (elevenlabs.io › your profile › API Keys). The free plan works; each shout-out uses about one credit per character. The key needs Text to Speech, Voices (read), Models (read) and User (read).
- **A singing face set up in xLights**: a model with a face definition of the **node range** kind (the kind singing trees, pumpkins and faces from vendors come with). Image (matrix) faces aren't supported.
- **The face as a model in FPP.** If you upload your layout from xLights with FPP Connect, it's there already. Check **FPP › Input/Output Setup › Pixel Overlay Models**.

## Install

### Option A: FPP's Plugin Manager (recommended: gets updates)

1. In FPP, open **Content Setup → Plugin Manager**.
2. Paste this into the box at the top ("Find a Plugin or Enter a plugininfo.json URL") and press **Get Plugin Info**:

   ```
   https://raw.githubusercontent.com/Evankemp07/fpp-plugin-ShoutOuts/master/pluginInfo.json
   ```

3. Shout Outs appears at the top of the list. Press **Install**.

Later updates show up in Plugin Manager like any other plugin's.

### Option B: copy it straight to the player (from a Mac or Linux computer)

From this folder, run the install script with the player's address (or leave it off for `fpp.local`). It asks for the player's `fpp` password, which is `falcon` unless it was changed.

```bash
./install-on-fpp.sh 192.168.1.50
```

Run the same command again to update. The new page files are checked with the player's own PHP first; if one has an error, it says **NOT INSTALLED** and puts the old version back. Plugin Manager can't update a copy installed this way; see "Switching a copied install to Plugin Manager" below.

### Option C: without a terminal

1. On a Mac, run `./make-update.sh`. It packs the plugin into one file, `dist/ShoutOuts-update.sh`.
2. In FPP, open **Content Setup → File Manager** and upload that file. FPP puts it on the **Scripts** tab.
3. Select `ShoutOuts-update.sh` there and press **Run**.

Settings, the key and shout-outs are kept on updates. `dist/ShoutOuts-undo-update.sh`, run the same way, puts the previous version back.

Installing doesn't restart FPP or touch the show. The plugin starts switched **off**.

### Switching a copied install to Plugin Manager

Don't uninstall first: uninstalling deletes the settings, the ElevenLabs key and the shout-outs. Instead, turn the copied folder into Plugin Manager's kind of install. From a computer on the same network (it asks for the `fpp` password):

```bash
ssh fpp@fpp.local 'cd /home/fpp/media/plugins/fpp-plugin-ShoutOuts && git init -q && git remote add origin https://github.com/Evankemp07/fpp-plugin-ShoutOuts.git && git fetch -q origin && git checkout -q -f -B master origin/master && bash scripts/fpp_install.sh && echo Done'
```

Settings and shout-outs live outside the plugin's folder, so they're kept.

## Set up

Open **Status/Control → Shout Outs**.

1. **ElevenLabs voice:** paste the API key and press **Save** (it's checked with ElevenLabs and never shown again). Pick a **Voice**; ▶ plays ElevenLabs' sample. The sliders change how it speaks; **Voice volume** sets how loud shout-outs are next to your songs.
2. **Singing faces:** press **Open xlights_rgbeffects.xml…** and choose the file from your xLights show folder. Pick the xLights model, its face definition, and the FPP model it plays on (matched by name; check it), then **Add face**. Add every face that should talk; they all mouth every shout-out.
   - Choose colours for the outline, eyes and mouth, and the brightness.
   - The picture shows the first face. Press ▶ on a shout-out to watch it talk there.
   - With no playlist running, **Show every mouth shape on the real faces** steps through all ten shapes, one a second, so you can check the face on the real lights.
3. **When they play:**
   - **Shout-outs per break** and **Break after every N songs**.
   - **Playlists:** tick the show playlists to use; none ticked means any.
   - **Not right after items named:** e.g. `psa` keeps them from following your PSA.
   - **The rest of the show:** dark (default), or left as the last song left it. You can also softly light some pixel props in one colour. Don't tick moving heads or other DMX fixtures there.
4. Switch on **Play shout-outs between songs** at the top.

## Using it

- Type the message, pick a voice for just this one if you like, and press **Add to queue**. Making the voice takes a few seconds. **Add and hold** makes it now but plays it only after you press **Release**.
- Shout-outs play in queue order. ↑ ↓ reorder, ✕ removes, even one that's lined up for the coming break.
- **Play now** pauses the song, plays the shout-out, then resumes the song. With no show running, it plays right away (handy for testing).
- **Played** keeps the last 100, with **Queue again**.
- The dot by each one: blue queued, yellow plays after this song, green playing, hollow held, red problem.

## Better pronunciation

- **Model:** on **Voice**, pick **Eleven v4** (marked recommended); ElevenLabs says it handles names and numbers best. Multilingual v2 is the older default.
- **Pronunciations:** on **Voice**, add a word and how to say it ("Diffenderfer" → "Diff-en-der-fer", "Lainey" → "Lay-nee"). Every shout-out's voice is made with these respellings; the text you see stays as typed, and the mouth follows the respelled sounds. Split names into syllables with hyphens and capitalise the stressed part. With Eleven v4 you can also give IPA between slashes, like `/ˈdɪfəndɚfɚ/`.
- **Redo voice** (the ↻ button on a queued shout-out, or 🔁 in Telegram) makes a fresh take with the current model, settings and pronunciations. Takes vary, so redo one that sounds off. Each take uses ElevenLabs characters.

## AI writer (Claude)

Instead of typing a shout-out word for word, say what it should do, like "welcome the Johnson family to the light show and thank them", and Claude writes it.

1. Make a Claude API key at [platform.claude.com](https://platform.claude.com) (Settings, API keys). It needs credit on the account; each shout-out costs well under a cent with Claude Opus 5.5.
2. In the plugin, open **AI writer**, paste the key and press **Save** (it's checked with Anthropic and never shown again).
3. Optionally give the show's name, who's talking (a singing Christmas tree, a talking pumpkin…) and style notes ("rhyme when you can", "mention our hot cocoa stand").

On **Home**, switch to **Write it for me**, type the instruction and press:

- **Write it**: Claude's version goes in the box for you to check, edit and **Add to queue**. **Try another** writes a different one.
- **Write and queue**: straight into the queue, no review.

In Telegram, `/write <instruction>` sends you a draft with **Queue it**, **Another** and **Discard** buttons, and `/say <words>` queues exact words. On the Telegram page you choose whether a plain message is queued word for word or written by Claude.

Claude keeps shout-outs short (one or two sentences), fixes typos in ordinary words but keeps names as you spelled them, and doesn't invent details about people.

## Telegram

Queue shout-outs from your phone by messaging a Telegram bot. The player asks Telegram for new messages, so nothing on your network has to be opened up.

1. In Telegram, message **@BotFather**, send `/newbot`, and pick a name and a username ending in "bot". It replies with a token like `123456789:AAH…`.
2. In the plugin, open **Telegram**, paste the token and press **Save**. Use a bot made just for Shout Outs; a bot another plugin already reads can't be shared.
3. Press **Pair a chat**, then send the 6-digit code to your bot. The code works once, for 15 minutes. To pair a group chat, add the bot to it and send `/start` followed by the code there.

Only paired chats can use the bot; anyone else gets a polite no, so nobody else spends your ElevenLabs characters. Unpair a chat on the same page.

In a paired chat:

- **Any message** becomes a shout-out, made with the default voice (or, if you chose it on the Telegram page, an instruction Claude writes from). The bot says where it is in the queue, with **Play now**, **Hold** and **Remove** buttons.
- `/write <instruction>` has Claude write one (see AI writer); `/say <words>` queues exact words.
- `/queue` lists what's waiting, with buttons for each one.
- `/status` says whether shout-outs are on and what the show is playing.
- `/on` and `/off` turn playing between songs on and off.
- `/voices` changes the default voice.

With **Tell paired chats when a shout-out starts playing** ticked, the bot messages you as each one plays.

## How it fits into the show

- When a song from an allowed playlist starts, the plugin writes the next shout-out's voice (`ShoutOut-….wav`) and face sequence (`ShoutOut-….fseq`) into FPP's music and sequences folders, rewrites a playlist named **Shout Outs**, and sends FPP **Insert Playlist After Current**. FPP plays it when the song ends, then carries on with the next song. The files are deleted after it plays. Don't edit the Shout Outs playlist; it's rewritten each time.
- FPP has room for only one inserted playlist at a time. If a **viewer request** (Remote Falcon), a paid effect or another plugin inserts into the same gap, theirs plays and the shout-out waits for the next gap. The Activity list says when that happens.
- The face sequence runs at 40 frames a second and covers the whole yard: the faces talking and everything else off (or untouched, if you chose that).
- Mouth shapes come from when ElevenLabs says each letter is spoken, mapped to xLights' ten mouth shapes (AI, E, etc, FV, L, MBP, O, U, WQ, rest), and closed whenever the voice goes quiet. If the mouth looks early or late against what you hear (for example through an FM transmitter's delay), move **Mouth timing**.

## Troubleshooting

- **"The plugin's background program isn't running":** restart FPPD (the button at the bottom of FPP's pages).
- **"FPP has no model called …":** the layout changed. Upload it from xLights with FPP Connect, or remove and re-add the face.
- **ElevenLabs errors:** the page shows ElevenLabs' message. "Didn't accept the API key": paste a new key. Out of characters: check the usage line under ElevenLabs voice.
- **No sound:** shout-outs play through FPP's normal audio output, like the songs. Check a song plays sound first.
- **Logs:** Activity at the bottom of the page, or `/home/fpp/media/logs/plugin-fpp-plugin-ShoutOuts.log`.

## Privacy

The text of each shout-out, the chosen voice and your API key go to ElevenLabs (api.elevenlabs.io) to make the voice. If you use the AI writer, your instruction, the show name, speaker and style notes, and your Claude API key go to Anthropic (api.anthropic.com) so Claude can write the shout-out. If you set up a Telegram bot, the player talks to Telegram (api.telegram.org) with the bot's token, to read messages sent to the bot and to answer paired chats. Nothing else leaves the player. Shout-outs and their audio, the bot token and the paired chats' names stay in `plugindata/fpp-plugin-ShoutOuts/` and the plugin's settings until you delete them; uninstalling removes them all. Anyone who can open the player's web pages can use the plugin, like the rest of FPP.

## Files

| File | What it is |
|---|---|
| `shoutouts.py` | The program: ElevenLabs, lip sync, sequence writer, queue, and the background program that watches the playlist (Python 3, standard library only) |
| `shoutouts.php` | The page |
| `api.php` | FPP API routes for the page; each hands off to `shoutouts.py` |
| `scripts/` | FPP's install, uninstall, start and stop hooks |
| `install-on-fpp.sh`, `make-update.sh` | The two ways to install (above) |
| `tests/` | For development: offline checks, a stand-in FPP and ElevenLabs (`mock_server.py`), and a check against xLights' own Faces effect (`xlights_check.py`) |
