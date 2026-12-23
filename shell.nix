{
    pkgs ? import <nixpkgs> {},
    whipper ? pkgs.callPackage ./default.nix {},
    # To get accuraterip libs
    pythonPath ? with pkgs; lib.makeSearchPathOutput "lib" python3.sitePackages (
            [ whipper ] ++ whipper.propagatedBuildInputs
    ),
}:
pkgs.mkShell (finalAttrs: {
    name = "whipper-dev";
    inputsFrom = [ whipper ];

    buildPhase = ''
        ln -s ${whipper} /nix/var/nix/gcroots/whipper-dev
    '';

    shellHook = ''
        python3 setup.py install --home ./prefix
        export PYTHONPATH="${pythonPath}:$PYTHONPATH"
        fish && exit
    '';
})
