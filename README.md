Project structure:
```text
Wolt/
|   errors.py
|   graphfuncs.py
|   main.py
|   README.md
|   woltsys.py
|   api.py
|   apidemo.py

        
 ```

The routing system works by an algorithm,
when this algorithm receives a package to deliver,
the algorithm uses dijkstra to find the closest available drive to the pickup location,
after this drive is chose, it uses dijkstra to find him the fastest unblocked path.

In order to run the file, just install of the .py files and run main!

The assumptions I made are, when a road with a new distance is added to an already existing road,
I assumed that it replaces the former road, so there can only be one road between 2 sites.
Furthermore I assumed that each driver can be assigned to only one package at the time.