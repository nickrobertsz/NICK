ONE thing is wrong, change nothing else. The branch
```
        if node['op'] == 'unknown':
            return visit(node['source'], where, fn)
```
must become
```
        if node['op'] == 'unknown':
            visit(node['source'], where, fn)
            node['type'] = 'unknown'
            return 'unknown'
```
An unknown stage has the type 'unknown', not the type of its source.
