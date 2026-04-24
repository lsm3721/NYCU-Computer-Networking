import socket
import threading
import time

# Use NYCU's Net
HOST = "123.0.225.253"
PORT = 15119

FAMILY = socket.AF_INET
SOCKTYPE = socket.SOCK_STREAM
PROTO = socket.IPPROTO_TCP

def readFromServer(client):
    buf = ""
    
    # for handling the USERS command
    reading_users = False  
    users_unread_num = 0 
    user_list = [] 

    while True:
        try:
            data = client.recv(1024)
            if not data:
                print("[Server] Connection closed by server.")
                break
            
            buf += data.decode()
            
            # All responses ends with \n
            while '\n' in buf:
                line, buf = buf.split('\n', 1)
                msg = line.strip()
                
                # check if the users havn't been all read at first ===================================
                if reading_users:
                    user_list.append(msg) 
                    users_unread_num -= 1       
                    
                    # print out the user at one time
                    if users_unread_num == 0:
                        print("[Online Users] ----------------------")
                        print(f"Total: {len(user_list)}")
                        for u in user_list:
                            print(f"- {u}")
                        print("--------------------------------------")
                        
                        reading_users = False
                        user_list = []
                        
                    continue 
                # ======================================================================================
                
                # normal message processing 
                # (Python's string processing is so nice, it's much easier to handle the message than in C)
                if msg.startswith("USERS"):
                    words = msg.split(' ')
                    users_num = int(words[1])
                    
                    reading_users = True
                    users_unread_num = users_num
                    user_list = []
                        
                elif msg.startswith("FROM SERVER"):
                    print(f"[Server] {msg[12:]}")
                    
                elif msg.startswith("FROM"):
                    words = msg.split(' ', 2)
                    print(f"[{words[1]}]: {words[2]}")

                elif msg.startswith("WHISPER FROM"):
                    words = msg.split(' ', 3)
                    print(f"[Private - {words[2]}]: {words[3]}")
                        
                elif msg.startswith("OK"):
                    print(f"[Success] Action completed: {msg[3:]}")
                    
                elif msg.startswith("ERR"):
                    err_type = msg[4:]
                    if err_type == "NOUSER":
                        print("[Error] Cannot find the user you are trying to whisper.")
                    elif err_type == "RENAME":
                        print("[Error] Cannot rename. (Someone may already using the name)")
                    
                    # (The below are not supposed to happen)
                    elif err_type == "NOTLOGIN":    # solve by login loop
                        print("[Error] You are not logged in.")
                    elif err_type == "UNKNOWN":     # solve by input loop
                        print("[Error] Unknown command sent to server.")
                    else:
                        print(f"[Error] {err_type}")

        except Exception as e:
            print("Error during readFromServer: "+ str(e))
            break


def main():
    client = socket.socket(FAMILY, SOCKTYPE, PROTO)

    try:
        client.connect((HOST, PORT))
    except Exception as e:
        print("Error during connect: "+ str(e))

    # Login loop
    while True:
        username = input("Username: ").strip()
        if not username:
            continue

        client.sendall(f"LOGIN {username}\n".encode())

        try:
            data = client.recv(1024)
            msg = data.decode().strip()
            
            # check if login is successful or not
            if msg == "OK LOGIN":
                print("[Success] Login successful.")
                print("Commands: /quit, /list, /rename <new>, /w <user> <msg>")
                break  
            elif msg == "ERR LOGIN":
                print("[Error] Login failed. (Same username may be there already)")
            else:
                print(f"[Error] {msg}")
                
        except Exception as e:
            print(f"Error during login: {e}")
            client.close()
            return

    # after login is successful, start a thread to receive messages
    p = threading.Thread(target=readFromServer, args=(client,))
    p.start()

    # input loop
    while True:
        try:
            MSG = input("").strip()
            if not MSG:
                continue
            
            # transform instructions
            if MSG == "/quit":
                client.sendall("LOGOUT\n".encode())
                break

            elif MSG == "/list":
                client.sendall("LIST\n".encode())

            elif MSG.startswith("/rename "):
                name = MSG[8:].strip()
                client.sendall(f"RENAME {name}\n".encode())

            elif MSG.startswith("/w "):
                words = MSG.split(' ', 2)
                if len(words) == 3:
                    client.sendall(f"WHISPER {words[1]} {words[2]}\n".encode())
                else:
                    client.sendall(f"MSG {MSG}\n".encode())

            # public message is default
            else:
                client.sendall(f"MSG {MSG}\n".encode())

        except Exception as e:
            print("Error during input: "+ str(e))
            break

    time.sleep(0.1) # wait for the logout message
    client.close()
    print("Connection closed.")

if __name__ == "__main__":
    main()