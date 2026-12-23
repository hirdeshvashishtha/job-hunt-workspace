import os
import pwd
import sys

# Prepare the mounted data directory, then run the service without root.
if os.getuid() == 0:
    user = pwd.getpwnam("app")
    os.chown("/data", user.pw_uid, user.pw_gid)
    os.setgroups([])
    os.setgid(user.pw_gid)
    os.setuid(user.pw_uid)
os.execvp(sys.argv[1], sys.argv[1:])
