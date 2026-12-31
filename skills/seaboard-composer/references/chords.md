# Chord dictionary

A Seaboard is a continuous keyboard. A chord is several simultaneous finger contacts. Any combination fitting its physical range can be written as a note list. The 26 fixed qualities and two scale-based generators below are Composer shortcuts. They also work on a single-key trigger before arpeggiation.

## Chord formulas

Each number is a semitone distance above the root. The example starts at C4. Accidentals show harmonic spelling. In JSON use MIDI numbers or single sharps and flats.

| Type | Semitones | Notes on C | How it works |
|---|---|---|---|
| maj | 0 4 7 | C E G | A major third establishes a major tonic. |
| min | 0 3 7 | C Eb G | A lowered third establishes a minor tonic. |
| power | 0 7 | C G | An open fifth leaves the third to another voice. |
| dim | 0 3 6 | C Eb Gb | Two stacked minor thirds create tension. |
| aug | 0 4 8 | C E G# | Raise the fifth to approach A by a half step. |
| sus2 | 0 2 7 | C D G | Replace the third with a second, then resolve D to E. |
| sus4 | 0 5 7 | C F G | Replace the third with a fourth, then move F down to E. |
| 6 | 0 4 7 9 | C E G A | Add the sixth to a major triad for a gentle ending. |
| m6 | 0 3 7 9 | C Eb G A | A natural sixth brightens the minor triad. |
| 7 | 0 4 7 10 | C E G Bb | E and Bb pull toward F and A in an F-major resolution. |
| m7 | 0 3 7 10 | C Eb G Bb | A minor triad with a minor seventh works as ii in Bb. |
| maj7 | 0 4 7 11 | C E G B | A leading tone colors the major tonic. |
| dim7 | 0 3 6 9 | C Eb Gb Bbb | Four equal minor-third steps around the octave. Bbb sounds as A. |
| m7b5 | 0 3 6 10 | C Eb Gb Bb | Half-diminished, often ii before F7 in Bb minor. |
| mMaj7 | 0 3 7 11 | C Eb G B | The major seventh adds a leading tone over minor harmony. |
| 7sus4 | 0 5 7 10 | C F G Bb | Resolve F to E to reveal the dominant seventh. |
| add9 | 0 4 7 14 | C E G D | Add high D to major while leaving out the seventh. |
| madd9 | 0 3 7 14 | C Eb G D | Add high D over the minor triad. |
| 9 | 0 4 7 10 14 | C E G Bb D | Extend the dominant seventh by a ninth. |
| m9 | 0 3 7 10 14 | C Eb G Bb D | A ninth above minor seventh leaves a melodic top note. |
| maj9 | 0 4 7 11 14 | C E G B D | Add a ninth above the major seventh. |
| 11 | 0 4 7 10 14 17 | C E G Bb D F | Full dominant stack. Separate the third and eleventh in the voicing. |
| m11 | 0 3 7 10 14 17 | C Eb G Bb D F | The fourth above a minor ninth supports a suspended melody. |
| 13 | 0 4 7 10 14 17 21 | C E G Bb D F A | Full dominant stack through the sixth in the next octave. Reserve seven channels. |
| 7b9 | 0 4 7 10 13 | C E G Bb Db | Lower the ninth for a half-step resolution to C. |
| 7#9 | 0 4 7 10 15 | C E G Bb D# | The raised ninth adds a minor-third color above a major third. |
| triad | degrees 1 3 5 | C E G | Stack alternate scale members. D in C major produces D F A. |
| seventh | degrees 1 3 5 7 | C E G B | Add one more alternate member. G in C major produces G B D F. |

## Voicing and playing

Use `"notes":[[0,["C4","E4","G4"],2]]` for a written voicing. For independent bends or different pressure curves, give each finger its own event at the same time. Use `"chords":{"type":"triad"}` on the track for one input root per event, or set `chord` on individual notes. A per-note object overrides the corresponding track defaults.

~~~json
{
  "model":"rise-2","tone":"velvet","bpm":86,"semitoneLegato":false,
  "notes":[
    {"at":0,"note":"D4","chord":"m7","dur":1.85},
    {"at":2,"note":"G3","chord":{"type":"7","inversion":1},"dur":1.8},
    {"at":4,"note":"C4","chord":{"type":"maj9","bass":true},"dur":3.5}
  ]
}
~~~

- `inversion` lifts the lowest note by an octave for each step. 0 means root position. A C-major first inversion gives E4 G4 C5. The largest allowed value is one less than the number of chord tones.
- `adaptive:true` chooses a voicing close to the preceding chord by lowering upper voices. Use it separately from fixed inversion. Keep events in chronological order. `bass:true` adds the root one octave lower after voicing.
- `"scale":{"root":"C4","mode":"major"}` snaps input pitches to the nearest scale member, with ties going down. Fixed formulas keep their intervals after snapping. With no explicit scale, triad and seventh use C major and require a scale root note from that collection.
- Supported scales are major, minor, dorian, phrygian, lydian, mixolydian, locrian, harmonic-minor, pentatonic (major), minor-pentatonic, blues and chromatic. Scale chords count alternate members of the selected collection, even on five-note scales.
- Check the lowest bass and highest extension on the physical surface before octave shifting. Set `semitoneLegato:false` for adjacent fingers on a 5D surface. GRAND always joins neighboring keys. Move one note to another octave or use a written spread voicing. Glide Lock is monophonic. Release it for chords or arpeggiate them.
- A named chord shares its root event's curves. Keep enough MPE members for every overlapping voice, including other arpeggio layers. For longer stacks on a narrow BLOCK, omit a fifth with a written note list, spread across modules, or change register on another track.
