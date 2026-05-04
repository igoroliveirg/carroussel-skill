# Carroussel Skill

Skill para gerar carrosséis de Instagram em formato post estilo X/Twitter: roteiro → avatar/ativos reais → imagens 1024×1280 → auditoria → legenda.

Funciona em três modos:

- **Claude Code / Claude Skills**: instala em `~/.claude/skills/carroussel`
- **OpenClaw**: instala em `~/.openclaw/skills/carroussel`
- **Codex / agentes sem sistema de skills**: usa o `AGENTS.md` gerado ou cola `BUNDLE.md` no contexto do agente

## O ponto mais importante

A skill **não vem travada na identidade do criador**. Antes do primeiro carrossel, ela configura a identidade da pessoa que vai postar:

- nome que aparece no card
- @handle exato
- idioma/voz
- foto de perfil/headshot
- avatar circular fixo para manter consistência entre slides

Rode uma vez:

```bash
python skill/scripts/setup_identity.py
```

Isso cria:

```text
~/.carroussel/identity.json
~/.carroussel/avatar_circle.png
```

O `carousel.py` carrega essa identidade automaticamente quando o manifesto não trouxer `display_name`, `handle` ou `avatar_path`.

## Instalação rápida

```bash
git clone https://github.com/<owner>/carroussel-skill.git
cd carroussel-skill
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python skill/scripts/setup_identity.py
```

Depois siga uma das instalações em [`INSTALL.md`](INSTALL.md).

## OpenAI key

Use variável de ambiente ou arquivo local:

```bash
export OPENAI_API_KEY="sk-..."
# ou
echo "sk-..." > ~/.openai_key
chmod 600 ~/.openai_key
```

Nunca commite `.openai_key`, fotos pessoais, outputs ou chaves.

## Estrutura

```text
skill/
  SKILL.md
  assets/prompt_template.txt
  references/*.md
  scripts/carousel.py
  scripts/get_subject_photo.py
  scripts/make_avatar.py
  scripts/setup_identity.py
memory/
  feedback_*.md
install/
  install-claude.sh
  install-openclaw.sh
  make-codex-agents.sh
```

## Exemplo de pedido ao agente

> Gere um carrossel de 2 slides sobre Sam Altman usando minha identidade configurada.

A IA deve pedir identidade se ainda não existir, gerar/usar `avatar_circle.png`, montar o `slides.json`, buscar foto real quando for figura pública e renderizar os PNGs.
