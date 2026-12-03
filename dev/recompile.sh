#!/bin/bash
# Compile spec.yaml from the dev environment's installed tasks (--from-env): no
# throwaway environment solve. Pass --update to bump VERSION.yaml.

flags=$*

pixi update --manifest-path pixi.toml

# (re)initialize dot executable to ensure graphviz is available
pixi run --manifest-path pixi.toml -e dev dot -c

echo "compiling spec.yaml with flags '--from-env --clobber ${flags}'"

command="pixi run --manifest-path pixi.toml -e dev \
wt-compiler compile --spec spec.yaml --from-env \
--pkg-name-prefix=ecoscope-workflows \
--results-env-var=ECOSCOPE_WORKFLOWS_RESULTS \
--clobber ${flags}"

exec $command
