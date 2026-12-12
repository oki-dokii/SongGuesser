# Technical requirements
Deliver a responsive browser game with no install or login. Use Python standard-library HTTP and browser Web Audio for local development. Each genre resets at midnight Asia/Kolkata. Daily selection is deterministic across devices. Persist attempt and result per browser, date and genre. Validate suggested titles before consuming an attempt. Clip durations are 0.1, 0.5, 1, 2 and 5 seconds.

Pilot acceptance: two devices receive the same puzzle, reload restores progress, repeated playback consumes no attempt, five skips reveal the answer, a correct guess ends the round, and shared text omits the title. Production requires cross-device session storage if accounts are introduced.
