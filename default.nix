{
  lib,
  python3,
  nix-gitignore,
  installShellFiles,
  wrapGAppsNoGuiHook,
  gobject-introspection,
  libcdio-paranoia,
  cdrdao,
  libsndfile,
  glib,
  flac,
  sox,
  util-linux,
  testers,
  whipper,
}:

let
  bins = [
    libcdio-paranoia
    cdrdao
    flac
    sox
    util-linux
  ];
in
python3.pkgs.buildPythonApplication (finalAttrs: {
  pname = "whipper";
  version = "0.0.0.dev";
  pyproject = true;

  src = nix-gitignore.gitignoreSource [] ./.;

  nativeBuildInputs = [
    installShellFiles
    wrapGAppsNoGuiHook
    gobject-introspection
  ];

  build-system = with python3.pkgs; [
    docutils
    setuptools-scm
  ];

  propagatedBuildInputs = with python3.pkgs; [
    musicbrainzngs
    mutagen
    pycdio
    pygobject3
    ruamel-yaml
    discid
    pillow
    packaging
    setuptools_80
  ];

  buildInputs = [
    libsndfile
    glib
  ];

  nativeCheckInputs =
    with python3.pkgs;
    [
      twisted
      pytestCheckHook
    ]
    ++ bins;

  dontWrapGApps = true;

  outputs = [
    "out"
    "man"
  ];
  postBuild = ''
    make -C man
  '';

  preCheck = ''
    # disable tests that require internet access
    # https://github.com/JoeLametta/whipper/issues/291
    substituteInPlace whipper/test/test_common_accurip.py \
      --replace "test_AccurateRipResponse" "dont_test_AccurateRipResponse"
    export HOME=$TMPDIR
  '';

  postInstall = ''
    installManPage man/*.1
  '';

  preFixup = ''
    makeWrapperArgs+=(
      "--prefix" "PATH" ":" "${lib.makeBinPath bins}"
      "''${gappsWrapperArgs[@]}"
    )
  '';

  passthru.tests.version = testers.testVersion {
    package = whipper;
    command = "HOME=$TMPDIR whipper --version";
  };

  meta = {
    homepage = "https://github.com/whipper-team/whipper";
    description = "CD ripper aiming for accuracy over speed";
    license = lib.licenses.gpl3Plus;
    platforms = lib.platforms.unix;
    mainProgram = "whipper";
  };
})
