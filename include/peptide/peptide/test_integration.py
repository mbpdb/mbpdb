"""Integration tests: requests through the full URL/middleware stack, and the
search core run against a small fixture database.

Run: python3 manage.py test peptide   (from include/peptide)

Homology search (BLAST) is not covered here: it needs a built BLAST database.
These tests cover the exact-match and truncated paths, which use the ORM only.
"""
import csv
import io

from django.test import TestCase, override_settings
from django.utils import timezone

from .models import ProteinInfo, PeptideInfo, Function, Reference
from .tasks import pepdb_search_tsv_line_manual

LOCMEM_CACHE = {'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'}}
# Production uses a manifest storage that only exists after collectstatic.
PLAIN_STATIC = 'django.contrib.staticfiles.storage.StaticFilesStorage'


def _make_fixture():
    prot = ProteinInfo.objects.create(
        header='>sp|P02666|CASB_BOVIN', pid='P02666',
        seq='RELEELNVPGEIVESLSSSEESITRINKKIEKFQSEEQQQTEDELQDKIHPFAQTQSLVYPFPGPIPNSLPQNIPPLTQTPVVVPPFLQPEVMGVSKVKEAMAPKHKEMPFPKYPVEPFTESQSLTLTDVENLHLPLPLLQSWMHQPHQPLPPTVMFPPQSVLSLSQSKVLPVPQKAVPYPQRDMPIQAFLLYQEPVLGPVRGPFPIIV',
        desc='Beta-casein', species='Bovine')
    pep = PeptideInfo.objects.create(
        peptide='YPFPGPI', protein=prot, intervals='60-66', length=7,
        time_approved=timezone.now())
    fn = Function.objects.create(pep=pep, function='Opioid')
    Reference.objects.create(
        func=fn, title='Beta-casomorphin-7', authors='Author A', abstract='',
        doi='10.1000/bcm7', ic50=None)
    return prot, pep


class HealthAndRedirectTest(TestCase):
    def test_health_answers_before_host_validation(self):
        # The ACA probe uses an IP Host header that is not in ALLOWED_HOSTS.
        resp = self.client.get('/health/', HTTP_HOST='100.100.1.254')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.content, b'ok')

    def test_old_peptiline_paths_redirect_permanently(self):
        cases = {
            '/peptiline/': 'https://peptiline.nws.oregonstate.edu/',
            '/peptiline/data_analysis/?x=1': 'https://peptiline.nws.oregonstate.edu/data_analysis/?x=1',
            '/peptiline/supplementals/': 'https://peptiline.nws.oregonstate.edu/supplementals/',
        }
        for path, target in cases.items():
            with self.subTest(path=path):
                resp = self.client.get(path)
                self.assertEqual(resp.status_code, 301)
                self.assertEqual(resp['Location'], target)


@override_settings(CACHES=LOCMEM_CACHE, STATICFILES_STORAGE=PLAIN_STATIC)
class PageRenderTest(TestCase):
    def setUp(self):
        _make_fixture()

    def test_search_page_lists_database_functions(self):
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Opioid')

    def test_static_tool_pages_render(self):
        for path in ('/about_us/', '/pepex/', '/peptide_search/'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)


class SearchCoreTest(TestCase):
    HEADERS = ['search', 'pid', 'peptide', 'desc', 'species', 'intervals', 'function',
               'ad', 'ic50', 'it', 'im', 'ptm', 'title', 'authors', 'abstract', 'doi',
               'option', 'matrix']

    def setUp(self):
        _make_fixture()

    def _search(self, peptide, option='sequence', function=None):
        out = io.StringIO()
        results = pepdb_search_tsv_line_manual(
            csv.writer(out), PeptideInfo.objects.all(), peptide, [option],
            100, 'IDENTITY', False, None, function, None, False, self.HEADERS)
        return results, out.getvalue()

    def test_exact_match_returns_record_with_function_and_doi(self):
        results, tsv = self._search('YPFPGPI')
        self.assertEqual(len(results), 1)
        row = results[0]
        self.assertEqual(row['pid'], 'P02666')
        self.assertEqual(row['function'], 'Opioid')
        self.assertIn('10.1000/bcm7', row['doi'])
        self.assertIn('YPFPGPI', tsv)

    def test_exact_match_is_case_insensitive(self):
        results, _ = self._search('ypfpgpi')
        self.assertEqual(len(results), 1)

    def test_truncated_search_finds_containing_peptide(self):
        results, _ = self._search('FPGP', option='truncated')
        self.assertEqual(len(results), 1)
        self.assertIn('<b>FPGP</b>', results[0]['peptide'])

    def test_unknown_peptide_reports_absence(self):
        results, _ = self._search('WWWWWWW')
        self.assertEqual(len(results), 1)
        self.assertIn('does not exist in database', results[0])

    def test_function_filter_excludes_other_functions(self):
        results, _ = self._search('YPFPGPI', function=['ACE-inhibitory'])
        self.assertEqual(results, [])
