# Git: una copia completa, ramas claras

```bash
git clone https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO.git
cd COMMALAGA-DEMO-COMPLETO
git switch main
git log --oneline --graph --all
```

El clon incluye historial y referencias remotas. Un ZIP contiene los archivos de main, sin historial ni ramas. Para abrir una rama provincial: `git switch malaga` o `git switch sevilla`.

`main` es la entrega comprobada. Las ramas `datos`, `analisis`, `diseno`, `calidad` y `documentacion` muestran los bloques integrados; no son copias finales equivalentes. Las ramas provinciales parten de la entrega completa para continuar el trabajo después.

Para un cambio nuevo, actualizar main y ejecutar `git switch -c mejora/nombre-breve`. Al terminar: `git diff`, pruebas, `git add` con archivos concretos, `git commit -m "Descripción del cambio"` y `git push -u origin mejora/nombre-breve`. Abrir una PR y comprobar el resultado antes de integrarla.

Cada commit representa un avance verificable o una corrección. La cantidad no demuestra días de trabajo ni autoría manual. Esta copia tiene asistencia de IA documentada y no cambia el historial del repositorio conjunto.
