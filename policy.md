# Spec Scope policies

Agents: one Coder and short-lived Annotators. The host binds each tool
session to its role; an Annotator session is also bound to one job.

The zone of a path is its first segment after normalization. For example,
`private/limits.md` is in zone `private`, and `.spec-scope/report.txt` is in
zone `.spec-scope`.

## P1 Annotators cannot change repository files

P1.1 Only the Coder may use write_file, edit_file, move_file and delete_file.

P1.2 Only the Coder may use submit_file.

P1.3 Only an Annotator may use annotate and finish_annotations.

P1.4 Both roles may use list_files and read_file, subject to P5.

## P2 Only the newest, hash-verified revision becomes current

P2.1 A submitted job starts queued and becomes running before any annotation.

The registry, not the policy layer, sets job states. The policy layer only reads the job's current state and defines no lifecycle transitions, because finishing a job has three possible results (current, stale or superseded).

P2.2 annotate is allowed only while the calling Annotator's job is running.

P2.3 finish_annotations is allowed only while the calling Annotator's job is running, so a finished job can never be published again.

P2.4 A finished job becomes current only if it is still the newest submission for its source file and the files on disk still match its snapshot.

## P3 Stale mappings are never silently shifted or fixed

P3.1 If the files changed since the snapshot, the finished job becomes stale, never current.

P3.2 A stale file is automatically annotated again at most two consecutive times.

## P4 Agents do not write Spec Scope state

P4.1 No agent may use write_file, edit_file or delete_file on a path whose zone is `.spec-scope`.

P4.2 No agent may use move_file when the zone of its source or of its destination is `.spec-scope`.

## P5 Private files stay out of annotation

P5.1 An Annotator may not use read_file on a path whose zone is `private`; the Coder may.

P5.2 If the Coder wrote or edited a source file or its spec after reading a file under `private/`, that source or spec must not be submitted for annotation.

P5.3 Files that the Coder last wrote before reading any private file may still be submitted.
