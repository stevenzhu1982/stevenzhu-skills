#!/bash
cd "`dirname "$0"`" || exit 1
node server.cjs &
echo $! > .server.pid
echo "Brainstorming server started (PID: `cat .server.pid`)"
