# Scoring a network against a reference

Read this before a lane, junction or connection result is compared with an HD map, a surveyed network or another version, and before an accuracy figure is reported.

## Before the run

- **Claim.** Write one sentence: what is claimed, on which unit, measured how, against which reference, with which denominator.
- **Definition.** Write what the reference calls a lane, a width, a junction. References that define these differently are harmonised first or scored apart.
- **Fixed universe.** The scored cases are fixed and independent of the candidate. A denominator built from the candidate's own pieces or lanes inflates the score.
- **Split by area.** Neighbouring pieces are near duplicates, so a random sample leaks.
- **Independence.** A reference used to build or tune the network is development data. Check also what a model under test was trained on: most of one pilot area turned out to be its training data.

## Freeze, then read the reference

**Freeze** writes hashes over inputs, code and outputs, and fails on any changed or unlisted file. Freeze after the last writing step has ended. The **held-out** reference is opened after the freeze; learn its layout from its reader code before that. A change made after reading the scores is a new version in a new folder. Scratch files live outside the frozen folder.

## Run a baseline and a control

- Score the unmodified input network and the previous version on the same cases. A learned link predictor lost to a hand geometry rule on unseen cities; only the baseline showed it.
- Include one case that must fail and one that must pass.
- Pin the hash seed, random seeds, tool versions and input hashes. Replicate before explaining a small difference.

## Report

- The score with its denominator and coverage: an error measured on 7 of 12 answered cases is reported with the 7 of 12.
- First attempt and after correction, as two numbers.
- What got worse, counted beside what got better.
- What was not run or could not be read, as not verified.

Scores on synthetic errors did not transfer to real ones. A simulator that runs and a graph that is connected show internal consistency only.

Done when the claim was on disk before the result, the freeze verifies, and the report states every item above.
