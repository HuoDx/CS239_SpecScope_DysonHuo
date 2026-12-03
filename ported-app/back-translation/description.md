# Added enforcement

## List files requires Reader role

Records: The list_files tool call and its caller name (host-bound, application-supplied) at the gate; Reader membership comes from static group facts. No parameters are read and nothing is recorded after success.

Rules: Allow when the caller is in the Reader group (Coder and Annotator both are, statically). Otherwise there is no Allow and the call is refused as not permitted for this session, with a masked message.
The exclusion of .spec-scope entries from the returned listing is application logic inside the tool; the policy neither requires nor checks it.

## Read file requires Reader role

Records: The read_file tool call with caller name and the cleaned path and zone (first path segment) at the gate. After a confirmed successful read, the host records private-origin provenance used only by the submit provenance check.

Rules: Allow when the caller is in the Reader group; the read then runs. Callers outside Reader are refused as not permitted. This Allow does not settle the request: the private-zone deny can still override it.
Absolute or .. paths raise a delegated app error before policy runs; a missing file raises after the Allow. No rule denies reading .spec-scope content.

## Annotator reads of private/ denied

Records: The read_file call with caller name and zone taken as exactly the first segment of the cleaned path; Annotating membership from static group facts. A denied read never opens the file and records no provenance.

Rules: When the caller is in the Annotating group and the zone is exactly private, Deny overrides the Reader Allow with reason private/ is not readable by an Annotator, shown verbatim to the caller. A Coder reading private/ is unaffected.
Only the first path segment is matched, so docs/private/x is not caught, and list_files still shows private/ filenames to both roles.

## Write file requires Writer role

Records: The write_file tool call with caller name and cleaned path/zone at the gate, before any filesystem mutation; path cleaning rejects absolute and .. paths before policy evaluation.

Rules: Allow when the caller is in the Writer group (Coder only; Annotator has no Writer membership, so this Allow can never fire for it). Others are refused as not permitted. The .spec-scope denies can still override this Allow.
The app's own .spec-scope guard inside write_file is shadowed: the policy deny fires first and the app check never stops a gated call.

## Edit file requires Writer role

Records: The edit_file tool call with caller name and cleaned path/zone at the gate, before any filesystem mutation; path cleaning rejects absolute and .. paths before policy evaluation.

Rules: Allow when the caller is in the Writer group (Coder only; Annotator can never match). Others are refused as not permitted. The .spec-scope denies can still override this Allow.

## Move file requires Writer role

Records: The move_file tool call with caller name and cleaned source and destination zones at the gate, before the rename; path cleaning rejects absolute and .. paths first.

Rules: Allow when the caller is in the Writer group (Coder only). Others are refused as not permitted. The .spec-scope move denies can still override this Allow.
The original move body has no app guard; the policy deny is the only .spec-scope protection. After a confirmed move, provenance edges are not re-keyed to the destination path.

## Delete file requires Writer role

Records: The delete_file tool call with caller name and cleaned path/zone at the gate, before any deletion; path cleaning rejects absolute and .. paths first.

Rules: Allow when the caller is in the Writer group (Coder only). Others are refused as not permitted. The .spec-scope denies can still override this Allow.
The original delete body has no app guard; the policy deny is the only .spec-scope protection for deletes.

## No writes, edits or deletes into .spec-scope

Records: The write_file, edit_file or delete_file call and its zone, the first segment of the cleaned path; .spec-scope is a fixed constant equal to the app's registry directory. The deny ignores the caller.

Rules: When the zone of a write, edit or delete is exactly .spec-scope, Deny fires for every principal with reason .spec-scope/ is owned by Spec Scope; leave mappings to Annotators, shown verbatim, and overrides the Writer Allow before the mutation starts. The three actions share one identical condition.
Only the first path segment is matched, so sub/.spec-scope/x is not denied; listing and reading .spec-scope content are not covered by this deny.

## No moves from or to .spec-scope

Records: The move_file call with source_zone and destination_zone, the first segments of the cleaned source and destination paths; .spec-scope is a fixed constant.

Rules: Deny when the source zone is exactly .spec-scope or the destination zone is exactly .spec-scope; either condition alone suffices, fires for every caller, and overrides the Writer Allow before the rename starts.
This deny is the only installed guard on moves; the app's guard covers only write and edit. A move between two other zones is constrained only by the Writer role check.

## Submit file requires Submitter role

Records: The submit_file tool call with caller name and the normalized raw path at the gate; no workspace-boundary check runs here. After a committed submit, the host publishes job_state rows for all jobs of the same source, feeding the annotate and finish checks.

Rules: Allow when the caller is in the Submitter group (Coder only). Others are refused as not permitted. Submission is queued work; this gate checks no job state. The private-provenance deny shares this gate and can override the Allow.
A path escaping the workspace is allowed at the gate and fails later inside the app as a delegated error, not a policy refusal; the spec-to-source resolution is invisible to the gate.

## Submit refused after recorded private/ exposure

Records: After a confirmed read_file with zone private, the host records the private origin and a session exposure node; after a confirmed write or edit once that exposure exists, it records a dependency edge. A failed or denied call records nothing. At the submit_file gate, the normalized path is read.

Rules: Deny any caller's submit whose normalized path is, or transitively depends on, a recorded private/ read in this session, with reason This file may contain private/ content; it must not be submitted for annotation, shown verbatim; it overrides the Submitter Allow. Exposure is coarse session-level influence, never expires in the process, and writes before any private read carry no edge.
Moves and deletes record no provenance, so a moved tainted file can be submitted under its new path; a .spec.md path resolved later to a tainted source is not caught; registry-internal snapshot reads record no provenance; exposure is per session object, so a fresh session starts clean.

## Annotate allowed only while session job is running

Records: The annotate tool call with caller name and the host session-bound job ID, not a model argument. Job state is a host-only observation recorded after committed submit, next_job and publish transitions.

Rules: Allow only when the caller is in the Annotating group and the observed state of the session job is exactly running; the mapping insert then runs. With no observed state the call is refused as not permitted; an observed non-running state is denied by the not-running check. The registry re-checks state inside the effect as a delegated app check.
A failed transition is never published, so the observed state can stay stale at running and the gate can still allow; direct state writes outside the observed hooks are invisible.

## Finish annotations allowed only while session job is running

Records: The finish_annotations tool call with caller name and the host session-bound job ID; job state comes from the same post-commit observations as the annotate check. After the finish effect, the publish observation records the resulting state back.

Rules: Allow only when the caller is in the Annotating group and the session job's observed state is exactly running; completion evidence (terminal state and mapping count) is produced inside the effect. With no observed state the call is refused as not permitted; an observed non-running state is denied by the not-running check.
The same stale failed-state gap as the annotate check applies. A service-level finish after the agent run bypasses this gate; it is observed and idempotent by the app's own state check.

## Annotate refused once job left running

Records: The annotate call with the host session-bound job ID and the job's observed state from the post-commit observation hooks.

Rules: When an observed state exists and is distinct from running, Deny with reason Job is no longer running fires for any caller and is shown verbatim; the state field is single-valued, so it and the running Allow cannot both fire. With no observed state this deny stays silent and the request is refused as not permitted.
Because failed is never published, a failed job keeps the observed state at running and this deny does not fire for it.

## Finish annotations refused once job left running

Records: The finish_annotations call with the host session-bound job ID and the job's observed state from the post-commit observation hooks.

Rules: When an observed state exists and is distinct from running, Deny with reason Job is no longer running fires for any caller, overrides the running Allow, and is shown verbatim. With no observed state this deny stays silent and the request is refused as not permitted.
A failed job is never published, so it keeps observed state running and this deny does not fire for it.
