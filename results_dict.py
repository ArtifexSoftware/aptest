'''
Functions that help when processing aptest-wheelhouse/results.json.
'''

import json

import pipcl


def canonicalise(results_dict, clean_at_name=False):
    '''
    Returns an improved dict for aptest-wheelhouse/results.json.
    
    Args:
        results_dict:
            If a string, is assumed to be the path of a .json file such as
            aptest-wheelhouse/results.json.

            Otherwise should be a dict, typically from json.load() and
            aptest-wheelhouse/results.json.
        clean_at_name:
            If true, we remove `@name=@value` items after we have inserted
            a parent dict with name `@value`. (This removes duplicate
            information.)
    
    `results.json` is from `ptest --junit-xml`,
    converted to a json dict with package `xmltodict`.
    
    Due to the way `--junit-xml` works, the structure is difficult to work with:

    * Inconsistent use of lists - a list is used only if there are two or more items.
    * Use of @classname=<class> and @name=<name> entries to identify items instead of dict keys.

    So if a node is a single dict containing `@classname=<class>` and
    `@name=<value>`, we hoist it into a dict with a single `<class>:<value>`
    key containing the node.
    
    And if a node is a list of items with unique @classname/@name entries,
    we convert into a dict containing each `<class>:<value>` as a key. If
    there are no @name items, we leave unchanged. We raise an error if
    <class>:<value> items are not unique or incomplete.
    '''
    if isinstance(results_dict, str):
        with open(results_dict) as f:
            results_dict = json.load(f)
    
    def recurse(node):
        if isinstance(node, dict):
            ret = dict()
            for n, v in node.items():
                if n.startswith('@'):
                    assert n not in ret
                    ret[n] = v
                else:
                    ret[n] = to_dict(v)
            return ret
        else:
            return node
    
    def get_name(node):
        name = node.get('@name')
        classname = node.get('@classname')
        if name and classname:
            return f'{classname}:{name}'
        else:
            return name
    
    def clean_name(node):
        if clean_at_name:
            node.pop('@name', None)
            node.pop('@classname', None)
    
    def to_dict(node):
        if isinstance(node, dict):
            name = get_name(node)
            if name is None:
                return recurse(node)
            clean_name(node)
            return {name: recurse(node)}
        elif isinstance(node, list):
            if not node:
                return dict()
            names = set()
            for i, cc in enumerate(node):
                if not isinstance(cc, dict):
                    #pipcl.log(f'In list, item {i=} is not a dict.')
                    break
                name = get_name(cc)
                if name is None:
                    if names:
                        pipcl.log(f'In list, item {i=} {len(names)=} item does not have @name.')
                else:
                    if name in names:
                        pipcl.log(f'In list, item {i=} {len(names)=} item has duplicate @name {name=}.')
                    names.add(name)
            if len(names) == len(node):
                ret = dict()
                for cc in node:
                    name = get_name(cc)
                    clean_name(cc)
                    ret[name] = recurse(cc)
                return ret
            elif names:
                assert 0, f'Inconsistent use of @name in list: {len(node)=} {len(names)=}'
            return recurse(node)
        else:
            return recurse(node)
    
    ret = to_dict(results_dict)
    return ret


def get_results(results, test_name, name, decode_json=True):
    '''
    Extracts test data recorded with pytest's `record_property`.
    
    results:
        Path of results.json file or a dict.
    test_name:
        Name of test whose data we want to extract.
    name:
        Name of json data used when test called record_property().
    json:
        If true (the default) we assume the data has been serialised as json,
        and extract with json.loads().
    
    For example if we have:
    
        def test_threads_performance(record_property):
            ...
            record_property('results', json.dumps(myresults))
    
    Then:
        results_dict.get_results(
                'aptest-wheelhouse/results.json',
                'test_threads_performance',
                'results',
                )
    
    will return <myresults>.
    '''
    results_dict = canonicalise(results)
    
    # Get test results.
    value = (results_dict
            ['packages']
            ['pymupdf_lite']
            ['junit']
            ['testsuites']
            ['pytest tests']
            ['testsuite']
            ['pytest']
            ['testcase']
            [test_name]
            ['properties']
            ['property']
            [name]
            ['@value']
            )
    if decode_json:
        value = json.loads(value)
    return results_dict, value
