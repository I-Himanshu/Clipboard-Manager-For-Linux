$ # Find all environment variables pointing to snap
env | grep -i snap

# Clear them all
for var in $(env | grep snap | cut -d= -f1); do
    unset $var
done

python3 hello_world.py


or 
env -i PATH=/usr/local/bin:/usr/bin:/bin HOME=$HOME DISPLAY=$DISPLAY XAUTHORITY=$XAUTHORITY /usr/bin/python3.12 hello_world.py