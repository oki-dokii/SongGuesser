# SongGuesser
Run `python3 server.py` and open http://localhost:8000. For phone testing on the same network use the host machine's LAN address and port 8000. The local prototype has three daily genre packs with three invented synth melodies each. A browser cookie restores progress from SQLite. Run tests with `python3 -m unittest`. See docs/ for product requirements, technical requirements, interaction design and backend architecture.

[Starter song candidates](catalogue/candidates.json) tracks recordings proposed for future daily rounds. Each entry identifies the song by artist or soundtrack. Playback clearance and a usable audio source are pending for all six.

For private practice, choose **Local songs** and select at least two audio files together. Filenames supply the guessable titles. The browser picks a mystery recording and plays progressively longer excerpts from its beginning. Selected recordings and guesses stay in the tab and expire on reload.

Random mix automatically includes audio files in `recordings/` on refresh. The filename without its extension is the guessable title. The localhost server uses FFmpeg to deliver the first five seconds. Audio files are ignored by Git. Supported extensions include MP3, M4A, WAV, FLAC, OGG, AAC and MP4. For a local MP4 with an audio track, the server extracts an audio-only preview on demand.

Random mix is audio-only and draws from local recordings and built-in melodies. The optional Playlist videos mode includes the six playlist picks using visible official YouTube embeds. Playback requires internet access and the uploader must allow embedding in your region. Player metadata can reveal the title. Buffering and device playback timing affect very short clues. Offline melodies remain available in the mode selector.
