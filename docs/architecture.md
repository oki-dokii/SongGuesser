# Backend architecture
Browser → daily HTTP handler → deterministic genre rotation → prototype melody catalogue. Browser schedules pitched notes for the unlocked duration. GET /daily accepts pack and returns day, candidates and melody. GET /guess accepts pack, day, title and end and returns correctness and an optional reveal. Stale dates return 409. Attempts are client-controlled for casual play.

For licensed recordings, store track metadata separately from playback grants. Model Track, Recording, Grant (territory, permitted game use, excerpt and delivery permissions, effective dates, evidence), DailyPuzzle and Attempt. Check active grants at scheduling and playback. Freeze a unique daily puzzle per date and genre. Use cleared excerpt assets and short-lived playback URLs. Move attempts and reveal decisions server-side before adding competitive rankings. Withdraw a track when its grant expires. Provider selection, commercial terms and catalogue coverage are open.

## Implemented round service (supersedes prototype flow above)
A persistent anonymous cookie identifies the browser. SQLite stores ordered guesses by player, India date and genre. POST /guess validates the expected turn inside a write transaction. GET /daily restores history. GET /clip renders only the unlocked WAV duration. The server reveals the title on a win or the fifth attempt.
