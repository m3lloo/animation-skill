# Story Writing Guide

`narration-format.md` decides how the story is told. This file adds general writing advice; if the two disagree, follow `narration-format.md`.

## Natural dialogue

- Write the way people actually speak in the story language. Avoid stiff, textbook lines unless the character is formal or old-fashioned.
- Forms of address, politeness and slang show relationship: keep them correct and consistent per character.
- Keep regional flavor consistent, and ask the user before leaning heavily on a dialect.
- Prefer subtext and understatement to blunt statements.
- Write each line fresh; never translate word-for-word. Re-read every line for naturalness and spelling.

## Poetic voice

Give the script a lightly figurative touch without making it flowery or hard to follow.

- **Where:** turning points and the ending. Everything else stays plain and spoken.
- **How:** concrete images over abstractions; metaphor and personification; a motif that returns changed (an umbrella, a lamp, a road); contrast (day/night, dry/wet, near/far).
- **Rhythm:** short lines with breath and parallel structure. Don't force rhyme or meter unless the user asks for a poem.
- **Keep it clear:** a listener must understand it in one hearing. Avoid cliches.
- **Labels:** mark lines `[poetic]` or `[natural]` so voice actors and the subtitle editor deliver them right.
- **Ratio:** a few lines per story, mostly near the turn and the ending. The rest is plain talk.
- Copy poetic lines exactly into `script/voices/*.md`, like every other line.

## Captions and audio

- Captions match the words as spoken. Put a second language in its own subtitle file.
- Don't split a word across caption lines. Use a font that supports the language's characters.
- Set the correct language code for speech recognition. For mixed-language audio, try auto-detect and compare.
- Expect errors on names and slang: compare with the approved script and mark uncertain words instead of guessing.
- Check that a text-to-speech voice supports the language well; if not, say so and suggest a human recording.

## Setting, culture and names

- Ground the story in specific, lived-in detail: homes, streets, food, clothes, weather, daily routines.
- Costumes, food and props must fit the region and era.
- Avoid stereotypes. Give characters specific personalities and agency.
- Portray religion, regions and communities accurately and respectfully; ask the user when unsure.
- No real brands, politicians or celebrities unless the user requests them and is entitled to use them.
- Use believable names for the setting, distinct in first letter and sound.
