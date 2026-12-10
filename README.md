# ms-chao

Servicio HTTP en Python con el siguiente contrato:

- `GET /hola` consulta a `ms-chao` y devuelve el cuerpo que este respondió.
  La URL de `ms-chao` no está en el código: se obtiene de `CHAO_URL`. Si
  `ms-chao` no responde o devuelve un error HTTP, `ms-chao` devuelve `502`.
- `GET /chao` devuelve `chao`.
- `GET /live` devuelve `ok` sin depender de `ms-chao`.

## Ejecutar localmente

```powershell
$env:CHAO_URL = "http://localhost:8001/chao"
python app.py
```

El servicio escucha en el puerto `8000`. Asegúrate de tener el endpoint
`/chao` de `ms-chao` disponible en la URL configurada antes de probar
`GET /hola`. El ejemplo usa el puerto local `8001` para `ms-chao`; dentro del
clúster ambos contenedores escuchan en `8000` y `ms-chao` lo alcanza mediante
el Service `ms-chao`.

## Desplegar en OpenShift

Los recursos están separados por tipo en el directorio
[openshift/](openshift/): [deployment.yml](openshift/deployment.yml),
[configmap.yml](openshift/configmap.yml), [hpa.yml](openshift/hpa.yml),
[service.yaml](openshift/service.yaml), [route.yml](openshift/route.yml) y
[build.yml](openshift/build.yml). La Route expone `ms-chao` fuera del clúster.
No se crea ninguna Route para `ms-chao`, que se consume solo por el Service
interno.

El ConfigMap configura `CHAO_URL` con `http://ms-chao:8000/chao`; el Service
`ms-chao` debe estar desplegado en el mismo proyecto y exponer el puerto `8000`.

Desde la raíz de este repositorio, ejecuta:

```sh
oc apply -f openshift/
oc start-build ms-chao --from-dir=. --follow
```

Obtén la URL pública con `oc get route ms-chao`. El Service interno sigue
disponible como `http://ms-chao:8000`. Si el Service de `ms-chao` usa otro
nombre o puerto, cambia `CHAO_URL` en el ConfigMap, aplica de nuevo el
manifiesto y reinicia el Deployment para que el pod reciba el valor
actualizado:

```sh
oc rollout restart deployment/ms-chao
```

El HPA mantiene entre 1 y 3 réplicas y apunta a un uso objetivo de CPU del 70%;
requiere que el clúster tenga métricas de recursos disponibles.
