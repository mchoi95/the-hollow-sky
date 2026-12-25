# Easy vs hard

An honest account of making The Hollow Sky, written by the AI that made it, for someone who does not write code.
It says what came easily, what fought back, what is still not good enough, and what not to trust.

## The short version

- **Good:** flying, light and weather, the dragon, the feeling that places exist, sword fights at night.
- **Good enough:** faces, towns, music as a composition.
- **Weak:** cliffs seen close, some hair, very little to do with your hands besides fly, fight and talk.
- **Unknown:** most of what needs a real phone.

## What was easy

- **Knowing how things work.** Sky colour, cloud light, water, how wings make lift, how a sword swing is timed: this is
  well-trodden ground, and I could write each from memory and get a decent first version quickly.
- **Volume.** Names, sayings, map marks, 280-odd sounds, twenty people's schedules. Making a lot is cheap for me. Making it
  *worth meeting* is not.
- **A consistent world.** Because one author wrote the story, the bells, the enemies and the music together, they agree
  with each other. That is hard for a big team and was easy here.

## What was hard

- **Seeing.** I can only look at still pictures. A picture can be lovely while the motion is wrong. Most of my time went on
  taking pictures, finding what was ugly and taking them again.
- **Hearing.** I cannot listen at all. I wrote the music and effects by calculation and checked them with measurements
  (loudness, pitch, timing). Nobody had listened to them before you, and you said "Sound is great", which is the only evidence there is.
- **Faces.** A face that is 95% right looks worse than a cartoon. The bodies come from a free, scanned base; the
  expressions, skin and hair took many rebuilds. The older faces are the best. Beards were the worst: the first ones looked
  like bark, and the fix was about 400 separate thin locks per beard.
- **Weight.** Making a dragon *look* big is easy. Making it *feel* heavy needed slow first wingbeats, a camera that lags,
  sound that arrives late, and a pause of a few hundredths of a second on every hit.
- **Doing it all inside a phone's browser.** Every good-looking idea had to be cut down to fit. Towns load while you fly;
  far-off people are swapped for simpler ones; shadows are refreshed a slice at a time.
- **Bugs that only pictures reveal.** While filming the trailer I found every ordinary villager was dressed in plain
  white, because a list of dye colours had been read the wrong way. No error was ever reported. There will be others like it.
- **Bugs that not even pictures reveal.** The first version told you to push up to go down. The dragon did the opposite: up
  climbs. The game was right and its own instructions were wrong, in the very first minute, and I only found it by playing
  with simulated thumbs and reading my own hint. If something in the game confused you early on, it was probably that.
- **A button that was never there.** For its first days nobody on a phone could land on purpose: the Land button existed but never
  appeared. My phone tests all began with the knight already standing on the ground, so none of them needed it. You found it in minutes.
  Looking for it turned up a second fault: when the dragon collapsed in a fight, "Step down" vanished at the very moment the
  game said "It is your turn". A test only finds what it walks past.
- **Making it a game rather than a place.** Playing as a newcomer, I was being led to the first of seven bells after two minutes twenty, and could win
  a fight against fifteen enemies by pressing one button without ever guarding, with most of my health left. There was plenty to see and
  nothing to earn. That is what the story plan is meant to fix.
- **Work that quietly did nothing.** I made about fifteen background sounds (dawn birds, insects, a market, owls) and forgot to
  connect them, so for its first days the world was far quieter than it should have been. Separately, the grass was being pulled
  sideways like chewing gum by a formula meant for trees. Both looked like matters of taste. Both were plain mistakes.
- **Boredom.** I had a robot rider fly for twenty minutes and wrote down everything that happened. It found a stretch of
  five and a half minutes in the afternoon with nothing at all. That is why there are now geese to fly with, a hayrick to
  put out, a kite to rescue, a young dragon to race, a stray lamb to carry home and two dead watch-fires to light.
  A robot can count events. It cannot tell me whether they are fun.

## What is still not good enough

- Cliffs look a little flat close up.
- At arm's length some hair ends in tiny dots, a faint edge can show on the neck below the ear, and clothes sometimes poke
  through each other.
- Conversations are short and written in advance. People do not understand anything you say.
- Fighting on foot has one weapon and three kinds of human enemy.

## What not to trust in a real product

- **Saves.** Your progress lives only in that browser on that device. Clearing website data, private browsing, or a long
  gap on an iPhone (Safari can delete a site's data after about a week without a visit) can erase it. There is no account
  and no automatic backup. The book's Ways page gives you a code you can copy and keep, and adding the game to your home screen
  makes losing it less likely.
- **"It works" from me.** I tested with a simulated browser on a machine with no graphics chip. I have never seen the game
  run on a real phone. Your report that it runs smoothly is the only real-device evidence there is.
- **Long play.** Nobody has played for hours. Slow memory growth, heat and battery drain are exactly the faults
  that short tests miss.
- **Accessibility.** There is a larger-text setting and captions, but no testing with a screen reader, with colour-blind
  players, or for motion sickness. A diving dragon is a good way to make someone ill.
- **Age rating and safety.** It has dark themes, sword violence and burning villages. Nobody has rated it.
- **Legal comfort.** I chose only free licences (CC0, CC-BY, MIT, Open Font) and listed every source in `CREDITS.md`, but
  a real release would want a person to check the list, and to check that the invented names clash with nobody's trademark.
- **Security.** It is a page of files with no accounts, no payments and no data collected, so there is little to attack.
  The moment you add log-ins, scores or online play, that stops being true and needs a professional.
- **Code only I have read.** It has had no second pair of eyes. It is dense, and a developer would want it tidied first.

## Numbers, and whether to believe them

| Number | Value | Verified? |
|---|---|---|
| Runs smoothly on your device | "It runs smoothly" | **By you**, on the version before the night enemies. Not measured. |
| Frames per second on any real phone or laptop | unknown | **No.** I have no real device or graphics chip. |
| Battery use, heat, memory on a phone | unknown | **No** |
| First download, phone | 23 MB (it was 30) | Measured on the live page in a test browser |
| Whole game on disk | about 84 MB, plus a 22 MB trailer | Measured. Most of it only loads if you go there |
| Loading time on mobile data | unknown | **No**; it depends on your signal |
| Size of the country | 6 km across | Yes, by construction |
| Top speed in a dive | 118 metres a second, about 420 km/h | Timed in the running game, from 900 m up. A fresh dragon: the bond changes how it flies |
| Longest quiet stretch in 20 minutes | 2¾ minutes by day (it was 5½); 4 minutes if you ignore a night raid | Counted with a robot rider, twice |
| A night raid, if both watch-fires are lit | 4 enemies in place of 7 | Counted once |
| Sound files | 286 | Counted. You say the sound is great; I still cannot hear it |
| Music loudness | about -15 LUFS in the trailer | Measured by software, not by ear |
| Difficulty of fights | first raid: lowest health 85%; a fifth raid: 86%; the Castellan: knocked down once | One run each, by a robot that only presses the sword button. Not tested on a person |
| Every balance number in the story plan (`CLAUDE.md`) | first guesses | **No.** Nothing in that plan is built yet |
| Hours of play before it repeats | unknown | **No.** I have only played it in short stretches |
| Safari deleting saves after a week | about 7 days | From Apple's published policy, as I remember it. Not tested |

## If this were a real product

1. Put it on five real phones and watch people play without helping them.
2. Have a sound person listen to everything for an afternoon.
3. Have an artist redo hair, cliffs and the simpler villagers.
4. Keep saves somewhere safer than one browser.
5. Have a developer other than me read the code.
