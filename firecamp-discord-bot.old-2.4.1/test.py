import requests

address = "https://google.comn"
port = 25565

sites = ["googlec.com"]
for site in range(len(sites)):
    if sites[site][:7] != "http://" and sites[site][:8] != "https://":
        sites[site] = "http://" + sites[site]
sites = list(set(sites))

if __name__ == "__main__":
    try:
        resp = requests.get(sites[0])
        print(resp.status_code)
    except Exception as e:
        print(e)