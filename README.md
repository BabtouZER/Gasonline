![Gasonline](./rsc/logo.png)

## Description
*Gasonline* is a Python project which creates a map of the price of Gasoline in every station in France. It collects the data from the API ([here](https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/prix-des-carburants-en-france-flux-instantane-v2/records)).

![Gasonline](./rsc/workflow.png)
*Gasonline project Workflow*

### Clone the project 
```
git clone https://github.com/BabtouZER/BDD_Project_S7.git
```
```
cd BDD_Project_S7
```

### Launch the project

On your computer, download : `Python` and `uv`. Then : 
#### Init the database
```
uv run reset_database.py
```

#### Pull the data from the API
```
uv run pull_data.py
```

#### Create the map
```
uv run init_map.py
```

#### Look at the map
Open the file : `carte_carburants.html`. It must look like : 

![Gasonline](./rsc/photo_map.png)

You can zoom in the map. To see the prices of the gasolines available, you must pass the mouse on a marker. To see the services available, click on it.


### Dev
Create an issue ([here](https://github.com/BabtouZER/BDD_Project_S7/issues)).
Do your modifications. Add your modified files with : 
```
git add <first_file> <second_file>
```

Commit with : 
```
git commit -m "closes #<number_of_your_issue_resolved>"
```

Push to the repo : 
```
git push origin main
```