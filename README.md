$env:ORACLE_USER="EVA_PROGRA_3"
$env:ORACLE_PASSWORD="inacap"
$env:ORACLE_DSN="localhost/xe"



DOCUMENTACION_IA 

1. Qué se solicitó Prompt principal | Se entregó a la IA la guía, la rúbrica y el contexto del proyecto. Luego se pidió: *"mira para poner un contexto en si más claro necesito que trabajes como un experto de programación en el cual lo principal que vas a trabajar sera la conexion sql, las inserciones sql, la conexion del codigo con una api externa, metodos para inserciones a la base de datos y para leer los datos en la base de datos y tambien tener muy en cuenta los try en caso de errores que ocurran en el codigo y como una regla para tener seria que no me hagas todo el trabajo si no que revises los codigos que te voy a mandar, hagas sugerencias y las cosas que sugiera y no entienda si me pases el codigo y una cosa extra a tener en cuenta seria las fechas en los registros.


2. Qué generó la IA | Corrigio errores principales que serian los de Credenciales escritas en el código, El programa se cerraba de golpe obtener_historial devolvía False, pero programa.py solo revisaba None, mensaje de error que mostraba datos internos,imprimía el error completo de Oracle, que puede revelar usuario o servidor, recomendo usar isalnum que acepta solo letras, números y guion bajo y rechaza espacios o símbolos, dejar la url separada de los methodos solo dejandolo en la clase indicador para en caso de que se use otra url solo remplazar esa api, arreglar metodo de convertir fecha, ayudar a obtener la api y mostrar en la terminal y codigo 




## Cómo configurar y ejecutar

Las credenciales de Oracle no están en el código. Antes de ejecutar, en la misma terminal se definen las variables de entorno $env:ORACLE_USER="EVA_PROGRA_3"
$env:ORACLE_PASSWORD="inacap"
$env:ORACLE_DSN="localhost/xe"
luego se ejecuta `python programa.py`