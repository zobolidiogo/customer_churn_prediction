curl.exe -X GET "http://127.0.0.1:8000/health"

curl.exe -X POST "http://127.0.0.1:8000/predict" -H "Content-Type: application/json" -d "@teste1.json"

curl.exe -X POST "http://127.0.0.1:8000/predict" -H "Content-Type: application/json" -d "@teste2.json"

curl.exe -X POST "http://127.0.0.1:8000/predict" -H "Content-Type: application/json" -d "@teste3.json"