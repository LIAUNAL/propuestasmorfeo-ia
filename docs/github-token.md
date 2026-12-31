# Configurar el acceso a GitHub

Morfeo se instala y funciona sin una cuenta de GitHub: el paquete está en PyPI y los repositorios que consulta son públicos. El token hace falta para **subir cambios** al marco (`git push`), abrir *pull requests* o clonar repositorios privados.

Los ejemplos usan la cuenta `amalvarezme` y el repositorio `LIAUNAL/propuestasmorfeo-ia`. Cámbialos por los tuyos.

El capítulo [Conectar GitHub](https://liaunal.github.io/propuestasmorfeo-ia/#github-1) de la guía interactiva muestra paso a paso la ruta del token clásico. Este documento cubre además el inicio de sesión en el navegador y los tokens *fine-grained*, limitados a los repositorios que elijas.

## La vía corta: iniciar sesión en el navegador

Si tienes [GitHub CLI](https://cli.github.com/), no necesitas crear el token a mano:

```bash
gh auth login --hostname github.com --git-protocol https --web
gh auth setup-git        # git usa la misma sesión
gh api user -q .login    # debe responder: amalvarezme
```

Para un servidor sin navegador, o cuando quieras limitar el acceso a un solo repositorio, genera un token.

## 1. Generar el token en GitHub

![Ruta en GitHub para generar el token y valores de ejemplo del formulario](assets/github-token.svg)

1. Inicia sesión en GitHub y abre **Settings** desde tu foto de perfil. Sigue por **Developer settings**, **Personal access tokens**, **Fine-grained tokens** y **Generate new token**. El enlace directo es <https://github.com/settings/personal-access-tokens/new>. GitHub puede pedirte que confirmes tu identidad.
2. Llena el formulario:

   | Campo | Valor de ejemplo |
   |---|---|
   | Token name | `morfeo-amalvarezme` |
   | Expiration | 90 días |
   | Resource owner | `LIAUNAL`, la organización dueña del repositorio |
   | Repository access | Only select repositories: `LIAUNAL/propuestasmorfeo-ia` |
   | Permissions | Contents: Read and write. Pull requests: Read and write |

   Agrega **Workflows: Read and write** solo si vas a modificar archivos de `.github/workflows/`.
3. Pulsa **Generate token** y copia el valor, que empieza por `github_pat_`. GitHub no lo vuelve a mostrar.

Este [enlace con el formulario prellenado](https://github.com/settings/personal-access-tokens/new?name=morfeo&target_name=LIAUNAL&expires_in=90&contents=write&pull_requests=write) trae el nombre, el dueño, la vigencia y los permisos; falta elegir el repositorio.

Si la organización exige aprobación, el token queda pendiente hasta que un administrador lo acepte y, mientras tanto, solo lee recursos públicos.

**Cuándo usar un token clásico.** Los tokens *fine-grained* no sirven si colaboras en un repositorio sin ser miembro de la organización. En ese caso entra a **Tokens (classic)** y marca `repo`, `workflow`, `read:org` y `gist`. Ese token alcanza todos los repositorios a los que llega tu cuenta, así que conviene darle una vigencia corta.

## 2. Usar el token en el computador

Con un token *fine-grained*, `read -rs` lo recibe sin mostrarlo en pantalla ni guardarlo en el historial:

```bash
read -rs GH_TOKEN && export GH_TOKEN    # pega el token y pulsa Enter
gh auth setup-git
```

La variable dura lo que dure esa terminal. Con un token clásico, `gh` puede guardar la sesión:

```bash
read -rs TOKEN                          # pega el token y pulsa Enter
printf '%s' "$TOKEN" | gh auth login --with-token
unset TOKEN
gh auth setup-git
```

Sin GitHub CLI, `git` pide las credenciales en el primer `push`. En **Password** va el token, no la contraseña de la cuenta:

```text
Username for 'https://github.com': amalvarezme
Password for 'https://amalvarezme@github.com': (pega el token; no se ve al escribir)
```

## 3. Comprobar que funciona

Desde la carpeta del repositorio, en una rama tuya:

```bash
gh api user -q .login           # debe responder: amalvarezme
git push --dry-run origin HEAD  # prueba el acceso sin subir nada
```

| Mensaje | Causa probable |
|---|---|
| `Authentication failed` | El token venció, se copió incompleto o se usó la contraseña de la cuenta |
| `403` o `Permission denied` | Falta *Contents: Read and write*, el repositorio no está seleccionado o la organización no ha aprobado el token |
| Responde otro usuario | Hay otra sesión activa; revisa `gh auth status` |

## 4. Cuidar el token

- Trátalo como una contraseña: no lo escribas en archivos del proyecto, en la URL del repositorio, en un chat ni en una captura.
- Si se filtra, bórralo de inmediato en <https://github.com/settings/personal-access-tokens> (o en <https://github.com/settings/tokens>, si es clásico) y genera otro.
- Cuando venza, genera uno nuevo y repite el paso 2.

Referencia: [documentación de GitHub sobre tokens de acceso personal](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens).
