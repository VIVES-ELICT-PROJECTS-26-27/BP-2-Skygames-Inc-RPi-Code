# Prototype: laptop -> App Service (WebSocket) -> kijkers + model

## Lokaal testen
npm install
npm start
- Zender:  http://localhost:8080/send.html   (token: dev-token)
- Kijker:  http://localhost:8080/view.html
- Model:   python model_client.py

## Naar Azure
az group create -n rg-videoproto -l westeurope
az appservice plan create -g rg-videoproto -n plan-videoproto --sku B1 --is-linux
az webapp create -g rg-videoproto -p plan-videoproto -n <unieke-naam> --runtime "NODE:20-lts"
az webapp config set -g rg-videoproto -n <unieke-naam> --web-sockets-enabled true --always-on true
az webapp config appsettings set -g rg-videoproto -n <unieke-naam> --settings INGEST_TOKEN=<sterk-token>
az webapp up -g rg-videoproto -n <unieke-naam>      (vanuit deze map)
