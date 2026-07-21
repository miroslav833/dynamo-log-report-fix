#!/bin/bash
# pytest and pytest-json-ctrf are baked (pinned) into environment/Dockerfile,
# so nothing is installed or downloaded at verify time.

mkdir -p /logs/verifier

pytest /tests/test_outputs.py -rA --ctrf /logs/verifier/ctrf.json
status=$?

if [ "$status" -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi

# Always exit 0: the reward file, not this script's status, carries the score.
exit 0
