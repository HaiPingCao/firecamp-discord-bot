import requests

# address = "https://google.comn"
# port = 25565

# sites = ["googlec.com"]
# for site in range(len(sites)):
#     if sites[site][:7] != "http://" and sites[site][:8] != "https://":
#         sites[site] = "http://" + sites[site]
# sites = list(set(sites))

# if __name__ == "__main__":
#     try:
#         resp = requests.get(sites[0])
#         print(resp.status_code)
#     except Exception as e:
#         print(e)

DEST_IP:str = "local"
DEST_PORT:int = 80

TARG_IP:str = "target"
TARG_USER:str = "user"
TARG_PORT:int = 8080

DAEMON:bool = True
ATOB:bool = True

if DAEMON:
    dae = " -N -f "
else:
    dae = " "
#REF: https://2coffee.dev/bai-viet/loi-ich-va-nhung-han-che-khi-su-dung-ssh-tunneling-cach-su-dung-ssh-tunneling
# REMOVE (-N -F) TO NOT RUN IN BACKGROUND
if ATOB:
    # (FW PORT A TO B)
    # A[EXCUTE COMMAND]->B ---- [LOCAL PORT FORWARDING]
    # ssh -L [PORT B]:[IP B]:[PORT A] (-N -f) [USER@IP A]
    cmd = f"ssh -L" + " " + f"{DEST_PORT}:{DEST_IP}:{TARG_PORT}" + dae + f"{TARG_USER}@{TARG_IP}"
    # DEST_PORT ->TARG_PORT(LOCAL)
else:
    # (FW PORT B TO A)
    # A[EXCUTE COMMAND]<-B ---- [REMOTE PORT FORWARDING]
    # ssh -R [PORT B]:[IP B]:[PORT A] (-N -f) [USER@IP A]
    cmd = f"ssh -R" + " " + f"{TARG_PORT}:{DEST_IP}:{DEST_PORT}" + dae + f"{TARG_USER}@{TARG_IP}"
    # TARG_PORT ->DEST_PORT(LOCAL)




if __name__ == "__main__":
    print(cmd)
