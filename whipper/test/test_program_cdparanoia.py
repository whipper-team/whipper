# -*- Mode: Python; test-case-name: whipper.test.test_program_cdparanoia -*-
# vi:si:et:sw=4:sts=4:ts=4

import os

from whipper.extern.task import task

from whipper.program import cdparanoia

from whipper.test import common


class ParseTestCase(common.TestCase):

    def setUp(self):
        # report from Afghan Whigs - Sweet Son Of A Bitch
        path = os.path.join(os.path.dirname(__file__),
                            'cdparanoia.progress')
        self._parser = cdparanoia.ProgressParser(start=45990, stop=47719)

        self._handle = open(path)

    def testParse(self):
        for line in self._handle.readlines():
            self._parser.parse(line)

        q = '%.01f %%' % (self._parser.getTrackQuality() * 100.0, )
        self.assertEqual(q, '99.6 %')


class Parse1FrameTestCase(common.TestCase):

    def setUp(self):
        path = os.path.join(os.path.dirname(__file__),
                            'cdparanoia.progress.strokes')
        self._parser = cdparanoia.ProgressParser(start=0, stop=0)

        self._handle = open(path)

    def testParse(self):
        for line in self._handle.readlines():
            self._parser.parse(line)

        q = '%.01f %%' % (self._parser.getTrackQuality() * 100.0, )
        self.assertEqual(q, '100.0 %')


class ErrorTestCase(common.TestCase):

    def setUp(self):
        # report from a rip with offset -1164 causing scsi errors
        path = os.path.join(os.path.dirname(__file__),
                            'cdparanoia.progress.error')
        self._parser = cdparanoia.ProgressParser(start=0, stop=10800)

        self._handle = open(path)

    def testParse(self):
        for line in self._handle.readlines():
            self._parser.parse(line)

        q = '%.01f %%' % (self._parser.getTrackQuality() * 100.0, )
        self.assertEqual(q, '79.6 %')
        self.assertEqual(self._parser.skips, 1)
        self.assertEqual(self._parser.drift_fixes, 0)
        self.assertEqual(self._parser.cache_errors, 0)
        self.assertEqual(self._parser.transport_errors, 24)
        self.assertEqual(self._parser.suspicious, {0})

    def testDriftAndCacheErrors(self):
        parser = cdparanoia.ProgressParser(start=100, stop=200)
        # words per frame is 1176; frame 150 is in range, frame 50 is not
        for line in ('##: 10 [dropped] @ %d' % (150 * 1176),
                     '##: 11 [duped] @ %d' % (50 * 1176),
                     '##: 13 [cache error] @ %d' % (150 * 1176)):
            parser.parse(line)
        self.assertEqual(parser.drift_fixes, 2)
        self.assertEqual(parser.cache_errors, 1)
        self.assertEqual(parser.skips, 0)
        self.assertEqual(parser.suspicious, set())

    def testOnlySkipsMarkSuspiciousPositions(self):
        parser = cdparanoia.ProgressParser(start=100, stop=200)
        words_per_frame = 2 * 588
        for callback in ('skip', 'transport error', 'dropped', 'duped'):
            parser.parse('##: 10 [%s] @ %d' %
                         (callback, 150 * words_per_frame))
        self.assertEqual(parser.skips, 1)
        self.assertEqual(parser.transport_errors, 1)
        self.assertEqual(parser.drift_fixes, 2)
        self.assertEqual(parser.suspicious, {50})

    def testSuspiciousFramesIncludeOffsetBoundarySectors(self):
        words_per_frame = 2 * 588

        # A positive fractional offset reads part of the next sector.
        parser = cdparanoia.ProgressParser(start=100, stop=200, offset=6)
        parser.parse('##: 6 [skip] @ %d' % (201 * words_per_frame))
        self.assertEqual(parser.suspicious, {100})

        # A negative fractional offset reads part of the previous sector.
        parser = cdparanoia.ProgressParser(start=100, stop=200, offset=-6)
        parser.parse('##: 6 [skip] @ %d' % (99 * words_per_frame))
        self.assertEqual(parser.suspicious, {0})

        # Whole-sector offsets map callback positions back to output frames.
        parser = cdparanoia.ProgressParser(start=100, stop=200, offset=588)
        parser.parse('##: 6 [skip] @ %d' % (101 * words_per_frame))
        self.assertEqual(parser.suspicious, {0})


class VersionTestCase(common.TestCase):

    def testGetVersion(self):
        v = cdparanoia.getCdParanoiaVersion()
        self.assertTrue(v)


class AnalyzeFileTask(cdparanoia.AnalyzeTask):

    def __init__(self, path):
        self.command = ['cat', path]

    def readbytesout(self, bytes_stdout):
        self.readbyteserr(bytes_stdout)


class CacheTestCase(common.TestCase):

    def testDefeatsCache(self):
        self.runner = task.SyncRunner(verbose=False)

        path = os.path.join(os.path.dirname(__file__),
                            'cdparanoia', 'PX-L890SA.cdparanoia-A.stderr')
        t = AnalyzeFileTask(path)
        self.runner.run(t)
        self.assertTrue(t.defeatsCache)
