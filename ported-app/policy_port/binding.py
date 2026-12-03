"""Host-generated fixed policy factory. Do not edit."""
from pathlib import Path
from policyweave.enforcement import Policy as _Policy

CONTRACT = {'fields': {'job_state': {'cardinality': 'one', 'type': 'symbol', 'unit': None, 'observedAt': None}, 'auto_retry_count': {'cardinality': 'one', 'type': 'number', 'unit': None, 'observedAt': None}}}
CALLS = {'read_file': {'path': 'symbol', 'zone': 'symbol'}, 'list_files': {}, 'write_file': {'path': 'symbol', 'zone': 'symbol'}, 'edit_file': {'path': 'symbol', 'zone': 'symbol'}, 'move_file': {'source': 'symbol', 'destination': 'symbol', 'source_zone': 'symbol', 'destination_zone': 'symbol'}, 'delete_file': {'path': 'symbol', 'zone': 'symbol'}, 'submit_file': {'path': 'symbol'}, 'annotate': {'job': 'symbol'}, 'finish_annotations': {'job': 'symbol'}, 'create_job': {'origin': 'symbol'}, 'start_job': {'job_id': 'symbol'}, 'publish_job': {'job_id': 'symbol', 'fresh': 'boolean'}, 'count_auto_retry': {'source': 'symbol'}}
MECHANISMS = ('capability', 'observations', 'provenance')
INVARIANTS = ()

def make_policy(**options):
    if {'bundle', 'mechanisms', 'invariants', 'observation_contract', 'call_contract'} & options.keys():
        raise ValueError('Cannot override the frozen policy binding.')
    return _Policy(Path(__file__).with_name('rules.dl'), mechanisms=MECHANISMS,
                   invariants=INVARIANTS, observation_contract=CONTRACT, call_contract=CALLS, **options)
