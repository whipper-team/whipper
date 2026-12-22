from subprocess import PIPE, DEVNULL, CalledProcessError, run

import logging
logger = logging.getLogger(__name__)


def encode(infile, outfile):
    """
    Encode infile to outfile, with flac.

    Uses ``-f`` because whipper already creates the file.
    """
    try:
        run(['flac', '--best', '--silent', '--verify', '-o', outfile, '-f',infile],
            check=True, text=True, stderr=PIPE, stdout=DEVNULL)
    except CalledProcessError as e:
        logger.exception('flac failed:')
        logger.exception(e.stderr)
        raise
