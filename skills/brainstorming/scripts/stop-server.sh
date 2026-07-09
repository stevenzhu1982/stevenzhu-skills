#!/bash
if [ -f .server.pid ]; then
  kill `cat .server.pid` 2>/dev/null
  rm .server.pid
  echo "Brainstorming server stopped"
else
  echo "No server PID file found"
fi
