# ATANOR-ADAM

A local-first cognitive core: it senses, remembers, answers from sourced facts, and keeps being the
same thing tomorrow. No model weights are downloaded, no sensor data leaves the device, and no
answer is produced that cannot be traced to what it came from.

ADAM is the entry tier of ATANOR. Its target is an ordinary old laptop.

    the whole perception and selfhood core     42 MB resident, torch never imported
    the moment torch is imported              +494 MB

That ratio is the design. Hearing, speaking, finding objects, keeping their identity across an
occlusion, segmenting a stream, and the loop that stays awake are all plain NumPy. The learned visual
encoder is 106 KB; what costs half a gigabyte is the runtime around it, not the model, which is why
naming is a tier you turn on rather than a thing you carry.

## What is actually here

**An ear built from nothing.** A cochleagram — forty logarithmically spaced bands, logarithmic
amplitude, onsets by rectified spectral flux. Not a speech-to-text adapter: every sound goes into one
sensory space, which is what "hear everything the way a person does, without a label per sound"
requires.

**A mouth that is ours.** Source–filter synthesis: a glottal pulse train with jitter, formant
resonators for the tract, a difference at the lips. It learns postures by speaking, listening to
itself with the ear above, and moving closer — no labels, no target parameters. Transitions are
first-class, because /ba/, /da/ and /ga/ share a vowel and differ only in where F2 comes from.

**Speaker normalisation.** Comparing spectra directly compares voices, not words: over four vowels
and three synthetic throats, the nearest neighbour of every sound was another vowel from the *same*
throat. Calibrating once per voice — the way the speech-perception literature describes people doing
it — recovers the word. On 40 real LibriSpeech speakers the identity pipeline made 115
identifications with zero errors, declining the rest.

**Objects that persist.** Surfaces that move together at one depth are cut into things; a thing that
passes behind something else keeps its identity when it re-emerges. Without that belief, every object
that disappears comes back a stranger — measured at 0.000 against 0.833 with it.

**One identity, several cues.** Nothing in it knows what a face or a voice is. An identity is a
bundle of cues and any cue retrieves the bundle, so adding a sense is another cue rather than a new
code path.

**A self that resumes.** Restarting the process is not a new birth: the same birth time, the same
narrative, the same accumulated self-model.

## Honesty

Every claim above is a measurement with a control, and the controls are in the tests. Where something
does not work, the code says so in the place it fails rather than in a changelog. Two examples that
stayed in:

- The vocabulary is six street words, so it names almost nothing indoors — and it *says* that when it
  answers, reporting how many regions it could not place and how small its vocabulary is, because the
  words alone would be a claim it cannot support.
- Formant recovery degrades at higher pitch. That is the harmonic comb sampling the envelope too
  sparsely, it is what real formant analysis also suffers, and the test pins it rather than hiding it.

## Running it

    pip install numpy scipy
    python -m pytest packages -q --import-mode=importlib
    python scripts/atanor_life.py 20        # twenty heartbeats, then stop

`ffmpeg` is needed to read media files. A microphone and camera are optional; without them the
corresponding senses report that they have nothing to listen or look with, which is a fact about now
and not a verdict.

## How this repository was assembled

Not by hand. `MANIFEST.json` records the entry points, the transitive import closure taken from them,
the data those files read, what was held back and why, which tests were dropped and why, and which
tests are known to fail here exactly as they fail upstream. Anything not reachable from an entry point
is not here.

Held back deliberately: GPU tiers, proof-only surfaces that would misrepresent themselves if
published as working, personal ledgers and life streams, and corpora too large to ship.

## Licence

See `LICENSE`.
