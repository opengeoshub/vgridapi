# vgridAPI 

## How to install and serve vgridAPI: 
- From source:
    ``` bash 
    > git clone https://github.com/thangqd/vgridapi.git
    > cd vgridapi
    > pip install -r requirements.txt
    > uvicorn vgridapi:serve --port [port_number] (optional, default port is 8000)
    ```
- Usage:
    ``` bash 
    > uvicorn vgridapi:serve --host 0.0.0.0 --port 5000 --reload
    ```
    Test: http://localhost:5000/api/vcode2geojson?vcode=z0x0y0
