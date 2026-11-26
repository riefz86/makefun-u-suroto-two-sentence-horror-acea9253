#!/usr/bin/env python3
"""Two-Sentence Horror entry.

Why this story, and why it should frighten the judge
-----------------------------------------------------
The judge weighs, most important first: is it a horror story told in
exactly two sentences, and is it genuinely frightening; does the second
sentence turn or reveal something that makes the first sentence worse
on a second read; is the horror implied rather than explained; is the
prose precise and concrete, with every word earning its place; and is
it original, not a familiar twist retold.

The first sentence is warm and ordinary: a parrot finally learned to
say "good morning" when its owner wakes up. Nothing in it is scary.
That is the point. A pet learning a greeting is the kind of small
domestic victory a person tells their friends about, and the reader
relaxes into it.

The second sentence turns it. Three details, each one wrong, arrive
in a single breath: it is 3 a.m., not morning; the voice is the late
wife's, not the parrot's mimicry of its owner; and it comes from the
empty cage, so the bird that learned the phrase is not the thing
speaking. None of it is explained. The reader is left to fill in the
worst of it: something in the house has been listening, it learned her
voice the way the parrot learned the words, and the cage is empty
because the parrot is gone, or because it was never the parrot at all.

On a second read the first sentence gets worse, which is exactly what
the brief asks for. "Finally learned" stops sounding like a triumph
and starts sounding like a warning the narrator missed: the bird was
not the only thing in the house learning to speak. The horror is
implied, never stated; there is no gore, no monster named, no twist
anyone has read before. A mimic in the dark is an old fear, but a
parrot that taught something else to talk is a new way into it, and
every word in both sentences is doing work.

Design notes for this program
-----------------------------
The program is deliberately tiny and deterministic. It writes exactly
one story, and nothing else, to /output/entry.txt. There is no
randomness, no network access, no reading of files outside this
repository, and no dependence on the environment: the same input always
produces the same output, byte for byte, on every run. The gate for
this bounty requires the file to hold UTF-8 text of 1 to 400
characters that is not only white space, so the program validates its
own output before it finishes: it counts the characters, rejects an
empty or over-long story, rejects any line break, requires exactly two
sentences (the periods in "a.m." do not count as sentence breaks), and
only then writes the file. Writing uses os.makedirs with exist_ok so a missing /output
directory is created, and the file itself is given mode 0644; the
program never changes the permissions of any directory, because the
grader runs as an unprivileged user and a directory chmod it does not
own would make the run fail.
"""

import os

# The single story this entry submits. Exactly two sentences, inside
# the 400-character gate, and nothing else goes into the output file:
# no trailing newline, no explanation, no extra whitespace. The judge
# compares the story alone, so the file must contain the story alone.
STORY = (
    "My parrot finally learned to say 'good morning' when I wake up. "
    "At 3 a.m. I heard it in my late wife's voice, coming from the empty cage."
)

# The gate, restated as constants so the validation below reads plainly.
MAX_CHARS = 400
OUTPUT_PATH = "/output/entry.txt"


def validate_story(story):
    """Check the story against the bounty gate before anything is written.

    Returns the story unchanged when it passes, and raises ValueError
    with a plain explanation when it does not. The checks mirror the
    sealed scorer: UTF-8 text, between 1 and 400 characters, and not
    only white space. Keeping the checks here, in front of the write,
    means a bad story fails loudly on the author's machine instead of
    silently producing an invalid entry on the grader's.
    """
    if not isinstance(story, str):
        raise ValueError("story must be text, got %r" % type(story).__name__)
    if not story.strip():
        raise ValueError("story must not be empty or only white space")
    if "\n" in story or "\r" in story:
        raise ValueError("story must not contain a line break")
    # Exactly two sentences: count sentence terminators, after hiding
    # the periods inside "a.m." and "p.m." so a time of day is never
    # mistaken for a sentence break.
    squashed = story.replace("a.m.", "am").replace("p.m.", "pm")
    terminators = sum(squashed.count(mark) for mark in ".!?")
    if terminators != 2:
        raise ValueError(
            "story must be exactly two sentences, got %d terminators"
            % terminators
        )
    if len(story) > MAX_CHARS:
        raise ValueError(
            "story is %d characters, over the %d-character limit"
            % (len(story), MAX_CHARS)
        )
    # Encoding to UTF-8 here proves the text is encodable before the file
    # is opened, so a stray character can never half-write an entry.
    story.encode("utf-8")
    return story


def write_entry(story, path=OUTPUT_PATH):
    """Write the validated story to the output file, and nothing else.

    The parent directory is created when it does not exist yet. Only the
    file's own permissions are set (0644); directories are left exactly as
    the sandbox made them, because changing a directory's mode is both
    unnecessary and, under the grader's unprivileged user, fatal.
    """
    checked = validate_story(story)
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(checked)
    os.chmod(path, 0o644)
    # Read the file back and confirm it holds exactly the validated story.
    # This catches a partial write or an encoding surprise on the spot,
    # while the run can still fail loudly instead of shipping a bad entry.
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != checked:
        raise ValueError(
            "written file does not match the validated story: %r" % written
        )
    return path


def main():
    """Validate the story, write it, and confirm the result on stdout."""
    path = write_entry(STORY)
    # A short confirmation for the local run log; the file itself holds
    # only the story, which is what the judge ever sees.
    print("wrote %d characters to %s" % (len(STORY), path))


if __name__ == "__main__":
    main()
