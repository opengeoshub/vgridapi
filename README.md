# vgridAPI 

## How to install and serve vgridAPI: 
- From source:
    ``` bash 
    > git clone https://github.com/opengeoshub/vgridapi.git
    > cd vgridapi
    > pip install -r requirements.txt
    > uvicorn vgridapi:serve --port [port_number] (optional, default port is 8000)
    ```
- Usage:
    ``` bash 
    > uvicorn vgridapi:serve --host 0.0.0.0 --port 5000 --reload
    ```
    Test: http://localhost:5000/api/tilecode2geojson?tilecode=z0x0y0
          http://localhost:5000/api/latlon2mgrs?latlonres=16.972741020001223,54.8437500000006,4
          http://localhost:5000/api/latlon2rhealpix?latlonres=16.972741020001223,54.8437500000006,13
          http://localhost:5000/api/isea3h2geojson?isea3h=0825245992,-35376
