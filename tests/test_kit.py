import json
import runpy
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from io import StringIO
from pathlib import Path
from unittest.mock import patch

KIT = Path(__file__).resolve().parents[1]
INSTALLER = KIT / "instalar.py"
STATE_SCRIPT = KIT / "skills/consciencia/consciencia.py"
VIDEO_SCRIPT = KIT / "skills/prompt-de-video/conferir_prompt_kling.py"
EXAMPLE = VIDEO_SCRIPT.with_name("exemplo.txt")


class TemporaryProject(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.project = Path(directory.name)

    def run_script(self, script, *args, expected=0):
        result = subprocess.run(
            [sys.executable, "-B", str(script), *map(str, args)],
            cwd=self.project, text=True, capture_output=True, check=False,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout + result.stderr


class InstallerTests(TemporaryProject):
    def install(self, *args, tool="codex", expected=0):
        return self.run_script(
            INSTALLER, "--ferramenta", tool, "--destino", self.project, *args, expected=expected,
        )

    def test_empty_project_each_tool(self):
        for tool, folder in {"claude": ".claude", "codex": ".agents", "gemini": ".gemini"}.items():
            with self.subTest(tool=tool):
                self.assertIn("Previstas: 6 de 6", self.install("--simular", tool=tool))
                self.assertEqual(list(self.project.iterdir()), [])
                self.assertIn("Instaladas: 6 de 6", self.install(tool=tool))
                base = self.project / folder / "skills"
                originals = {path.relative_to(KIT / "skills"): path.read_bytes()
                             for path in (KIT / "skills").glob("*/*") if path.is_file()}
                installed = {path.relative_to(base): path.read_bytes()
                             for path in base.glob("*/*") if path.is_file()}
                self.assertEqual(installed, originals)
                record = self.project / f".hyperboosters-{tool}.json"
                before = record.read_bytes()
                self.assertIn("Instaladas: 0 de 6", self.install(tool=tool))
                self.assertIn("Previstos para remoção: 9 arquivos", self.install("--simular", "--desfazer", tool=tool))
                self.assertEqual(record.read_bytes(), before)
                self.assertEqual(len(list(base.glob("*/SKILL.md"))), 6)
                self.assertIn("Removidos: 9 arquivos", self.install("--desfazer", tool=tool))
                self.assertEqual(list(self.project.iterdir()), [])

    def test_conflict_keeps_whole_skill_and_shows_diff(self):
        existing = self.project / ".agents/skills/consciencia/SKILL.md"
        existing.parent.mkdir(parents=True)
        existing.write_bytes(b"Minha skill local.\n")
        output = self.install("--simular")
        self.assertIn("-Minha skill local.", output)
        self.assertIn("+++ pacote/consciencia/SKILL.md", output)
        self.assertIn("Previstas: 5 de 6", output)
        self.assertIn("Instaladas: 5 de 6", self.install())
        self.assertFalse(existing.with_name("consciencia.py").exists())
        self.assertIn("Removidos: 7 arquivos", self.install("--desfazer"))
        self.assertEqual([path for path in self.project.rglob("*") if path.is_file()], [existing])
        self.assertEqual(existing.read_bytes(), b"Minha skill local.\n")

    def test_undo_keeps_edited_and_untracked_files(self):
        self.install()
        edited = self.project / ".agents/skills/hyperboosters/SKILL.md"
        original = edited.read_bytes()
        edited.write_bytes(b"Minha edicao.\n")
        extra = edited.with_name("notas.md")
        extra.write_bytes(b"Nota local.\n")
        self.assertIn("Removidos: 8 arquivos. Mantidos por alteração: 1", self.install("--desfazer"))
        self.assertEqual(edited.read_bytes(), b"Minha edicao.\n")
        self.assertEqual(extra.read_bytes(), b"Nota local.\n")
        edited.write_bytes(original)
        self.assertIn("Removidos: 1 arquivo.", self.install("--desfazer"))
        self.assertFalse(edited.exists())
        self.assertTrue(extra.exists())

    def test_refuses_a_linked_destination(self):
        directory = self.project / "outro"
        directory.mkdir()
        try:
            (self.project / ".agents").symlink_to(directory, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("Criação de atalhos indisponível.")
        self.assertIn("precisa ser uma pasta comum", self.install(expected=1))
        self.assertEqual(list(directory.iterdir()), [])

    def test_undo_rejects_out_of_scope_record(self):
        record = self.project / ".hyperboosters-codex.json"
        record.write_text(json.dumps({
            "version": 1, "files": {"../../../notas.md": "0" * 64}, "dirs": [],
        }), encoding="utf-8")
        self.assertIn("Registro inválido", self.install("--desfazer", expected=1))
        self.assertTrue(record.exists())

    def test_failed_record_write_rolls_back_the_new_copies(self):
        install = runpy.run_path(str(INSTALLER))["install"]
        base = self.project / ".agents/skills"
        record = self.project / ".hyperboosters-codex.json"
        with patch.dict(install.__globals__, {"save_record": self.fail_write}), redirect_stdout(StringIO()):
            with self.assertRaises(OSError):
                install(base, record, {"version": 1, "files": {}, "dirs": []}, False)
        self.assertEqual(list(self.project.iterdir()), [])
        self.assertIn("Instaladas: 6 de 6", self.install())

    @staticmethod
    def fail_write(*_):
        raise OSError("Falha de gravação simulada.")


class StateTests(TemporaryProject):
    def test_empty_read_and_initialization_are_safe(self):
        self.assertIn("Sem registro.", self.run_script(STATE_SCRIPT))
        self.assertEqual(list(self.project.iterdir()), [])
        self.run_script(STATE_SCRIPT, "--iniciar")
        path = self.project / ".consciencia/estado.json"
        notes = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(set(notes), {"decisoes", "prazos", "assinaturas", "projetos"})
        notes["projetos"].append({"nome": "Vídeo", "estado": "Em revisão"})
        path.write_text(json.dumps(notes, ensure_ascii=False), encoding="utf-8")
        previous = path.read_bytes()
        self.assertIn("Vídeo: Em revisão", self.run_script(STATE_SCRIPT, "--iniciar"))
        self.assertEqual(path.read_bytes(), previous)

    def test_summary_filters_expired_decisions_and_marks_old_reads(self):
        module = runpy.run_path(str(STATE_SCRIPT))
        text = module["summary"]({
            "decisoes": [
                {"texto": "Em vigor", "fonte": "reunião", "ate": "2026-03-03"},
                {"texto": "Decisão antiga", "fonte": "reunião", "ate": "2026-03-02"},
            ],
            "prazos": [
                {"texto": "Conferir prova", "ate": "2026-03-09"},
                {"texto": "Ler roteiro", "ate": "2026-03-01"},
            ],
            "assinaturas": [
                {"nome": "Editor de vídeo", "saldo": "leitura registrada", "fonte": "painel", "lido_em": "2026-03-02"},
                {"nome": "Editor de imagem"},
            ],
            "projetos": [{"nome": "Vídeo", "estado": "Em revisão"}],
        }, date(2026, 3, 3))
        self.assertIn("Em vigor", text)
        self.assertNotIn("Decisão antiga", text)
        self.assertIn("2026-03-01 (vencido): Ler roteiro", text)
        self.assertLess(text.index("Ler roteiro"), text.index("Conferir prova"))
        self.assertIn("leitura vencida", text)
        self.assertIn("Editor de imagem: desconhecido.", text)
        self.assertIn("Vídeo: Em revisão", text)

    def test_invalid_record_is_reported_without_writing(self):
        self.run_script(STATE_SCRIPT, "--iniciar")
        path = self.project / ".consciencia/estado.json"
        path.write_text('{"prazos":[{"ate":"amanhã","texto":"Revisar"}]}', encoding="utf-8")
        original = path.read_bytes()
        self.assertIn("prazos, item 1", self.run_script(STATE_SCRIPT, expected=1))
        self.assertEqual(path.read_bytes(), original)


class VideoTests(TemporaryProject):
    def test_readme_before_and_after(self):
        brief = self.project / "antes.txt"
        brief.write_text("Em três segundos, mostre uma laranja caindo da bancada e acertando um sino.", encoding="utf-8")
        self.assertIn("BARRADO: 0 planos", self.run_script(VIDEO_SCRIPT, brief, "--segundos", 3, expected=1))
        self.assertIn("PASSA: 2 planos, 0 referências numeradas.", self.run_script(VIDEO_SCRIPT, EXAMPLE, "--segundos", 3))

    def test_first_shot_must_be_one_and_intervals_must_touch(self):
        broken = self.project / "planos.txt"
        original = EXAMPLE.read_text(encoding="utf-8")
        broken.write_text(original.replace("\n1 (", "\n2 (").replace("\n2 (1.5", "\n3 (1.6"), encoding="utf-8")
        output = self.run_script(VIDEO_SCRIPT, broken, "--segundos", 3, expected=1)
        self.assertIn("Esperado plano 1, encontrado 2", output)
        self.assertIn("intervalo ou sobreposição", output)

    def test_reference_needs_a_numbered_file(self):
        brief = self.project / "roteiro.txt"
        brief.write_text("Sino: <<<image_1>>>.\n" + EXAMPLE.read_text(encoding="utf-8"), encoding="utf-8")
        self.assertIn("imagens da pasta []", self.run_script(VIDEO_SCRIPT, brief, expected=1))
        (self.project / "1_sino.png").touch()
        self.assertIn("PASSA: 2 planos, 1 referência numerada.", self.run_script(VIDEO_SCRIPT, brief))


if __name__ == "__main__":
    unittest.main()
