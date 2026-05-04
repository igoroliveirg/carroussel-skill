# INSTALL

## 0. Dependências

```bash
cd carroussel-skill
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

Configure a OpenAI key:

```bash
echo "sk-..." > ~/.openai_key
chmod 600 ~/.openai_key
# ou export OPENAI_API_KEY="sk-..."
```

Configure a identidade do usuário que vai postar:

```bash
python skill/scripts/setup_identity.py
```

---

## 1. Claude Code / Claude Skills

```bash
./install/install-claude.sh
```

Manual:

```bash
mkdir -p ~/.claude/skills/carroussel
cp -R skill/. ~/.claude/skills/carroussel/
```

Opcional: instalar memórias de produção no projeto Claude atual:

```bash
PROJECT=$(ls ~/.claude/projects/ | head -1)
mkdir -p ~/.claude/projects/$PROJECT/memory
cp memory/feedback_*.md ~/.claude/projects/$PROJECT/memory/
cat memory/MEMORY_index_block.md >> ~/.claude/projects/$PROJECT/memory/MEMORY.md
```

---

## 2. OpenClaw

```bash
./install/install-openclaw.sh
```

Manual:

```bash
mkdir -p ~/.openclaw/skills/carroussel
cp -R skill/. ~/.openclaw/skills/carroussel/
```

No agente OpenClaw, peça: “use a skill carroussel para gerar um carrossel…”. Se o agente não auto-descobrir skills, cole o conteúdo de `skill/SKILL.md` no workspace/instruções do agente.

---

## 3. Codex / agentes sem skills nativas

Codex não tem o mesmo sistema de `~/.claude/skills`. Use uma destas formas:

### Opção A — AGENTS.md local

```bash
./install/make-codex-agents.sh /caminho/do/projeto
```

Isso cria/atualiza um `AGENTS.md` com instruções para usar esta pasta como skill.

### Opção B — bundle de contexto

Cole `BUNDLE.md` no prompt/instruções do agente.

---

## Smoke test

```bash
python skill/scripts/carousel.py --help
python skill/scripts/get_subject_photo.py "Sam Altman" --out /tmp/sam-altman-subject --top 2
```
