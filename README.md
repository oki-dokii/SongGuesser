# SongGuesser
Run `python3 server.py` and open http://localhost:8000. Random mix and the Hindi and English daily challenges draw from the six titles in catalogue/candidates.json. Rounds need an available recording to start.

The loopback server reads title-named files from recordings/ and uses FFmpeg to produce audio-only clues. Supported formats include MP3, AAC, M4A, WAV, OGG, FLAC and MP4. Recordings are excluded from Git. Run the round integration test with `python3 -m unittest`.
