def selector():
    print("Would you like to build a hero-based comp or a team-based comp?\ntype 'hero' or 'team':")
    builder = input()
    while builder not in ("hero", "team"):
        print("Try again")
        builder = input()
    return builder
