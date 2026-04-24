# NYCU Computer Networking Midterm Project
## Environment & Execution
- **Language**: Python 3.x

- **Dependencies**: No external third-party libraries required (only uses built-in modules: `socket`, `threading`, `time`)

- **Execution**: 

   - If you want to run the TCP version, please enter the following command to start the client: 
   `python tcp_314581019.py`
   - You can also run the UDP version by `python udp_314581019.py`

## Usage Instructions
Upon starting the program, please enter your Username to log in. Once successfully logged in, you can use the following slash commands to interact:

- `/list` : List out all online users

- `/rename <newname>` : Rename yourself from `<username>` to `<newname>`

- `/w <username> <message>` : Send Direct Message to an online user.

- `/quit` : Log out and exit the program.

- `(Direct text input)` : Defaults to broadcasting a public message to all users (MSG).



## Message Formatting
   - Intercepts and parses all raw text responses from the server (e.g., `OK`, `ERR`, `FROM SERVER`)。
   - Converts them into readable, formatted tags, such as `[Success]`, `[Error]`, `[Server]`, `[Private - username]`, to improve user experience.



## Reflection
其實我這次在`LIST`回傳的東西卡了蠻久的

一開始沒使用buffer，以為可以一次直接拿收到的respose去做splite，但是在印users的迴圈一直遇到`IndexError: list index out of range`。

原本處理的邏輯像是下面這樣：
```python
elif msg.startswith("USERS"):

   lines = msg.split('\n')

   #######################################
   # 我想像的line[]結構
   # lines[0]    USERS <count>           #
   # lines[1]    <username1>             #
   # lines[2]    <username2>             #
   # ...                                 #
   # lines[n]    <usernameN>             #
   #######################################

   words = lines[0].strip().split(' ') # [USERS, <number>]
   user_num = int(words[1])

   print("[Online Users] ----------------------")
   print(f"Total: {user_num}")

   for i in range(1, 1 + user_num):
      user_name = lines[i].strip()
      print(f"- {user_name}")

   print("--------------------------------------")
```
後來上網爬了些文也問了AI，
也才真的切身學到TCP傳資料並不一定會一次完整傳完。


雖然從`user_num = int(words[1])`已經可以抓到有幾個user了
但是我在跑迴圈時，當初抓到的`line[]`裡面根本還沒有後面才接收到的那些user，陣列內容和user_num對不上，也因此頻頻跳出`IndexError: list index out of range`。

所以我最後加了一個buffer，又因為所有回應都會用\n結尾，所以我用\n作為拆開每一行的識別，如果遇到回傳的東西是USER就會把接下來幾行的回應存進user陣列，等到user數量正確後再一次輸出所有結果。