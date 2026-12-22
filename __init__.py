# coding: utf-8
"""
Base para desarrollo de modulos externos.
Para obtener el modulo/Funcion que se esta llamando:
     GetParams("module")

Para obtener las variables enviadas desde formulario/comando Rocketbot:
    var = GetParams(variable)
    Las "variable" se define en forms del archivo package.json

Para modificar la variable de Rocketbot:
    SetVar(Variable_Rocketbot, "dato")

Para obtener una variable de Rocketbot:
    var = GetVar(Variable_Rocketbot)

Para obtener la Opcion seleccionada:
    opcion = GetParams("option")


Para instalar librerias se debe ingresar por terminal a la carpeta "libs"
    
    pip install <package> -t .

"""

from time import sleep
import math
import json
import requests


DEFAULT_CONNECT_TIMEOUT = 30
DEFAULT_READ_TIMEOUT = 300
GET_READ_TIMEOUT = 60

def request(method, url, timeout=None, **kwargs):
    import requests

    default_connect_timeout = 30
    default_read_timeout = 300
    get_read_timeout = 60

    if timeout is None:
        timeout = GetParams("timeout_opcional")
    if timeout in (None, ""):
        timeout = (default_connect_timeout,
                   get_read_timeout if method.upper() == "GET" else default_read_timeout)
    else:
        message = "El timeout debe ser un número finito mayor que 0 segundos."
        try:
            values = timeout if isinstance(timeout, (tuple, list)) else (timeout, timeout)
            if len(values) != 2:
                raise ValueError
            timeout = tuple(float(value) for value in values)
        except (TypeError, ValueError, OverflowError):
            raise ValueError(message)
        if not all(math.isfinite(value) and value > 0 for value in timeout):
            raise ValueError(message)

    try:
        return requests.request(method, url, timeout=timeout, **kwargs)
    except requests.exceptions.ConnectTimeout:
        raise Exception(f"Could not connect within {timeout[0]:g} seconds.")
    except requests.exceptions.ReadTimeout:
        raise Exception(f"Server did not respond within {timeout[1]:g} seconds.")
    except requests.exceptions.ConnectionError as error:
        raise Exception(f"Connection error: {error}")


"""
    Obtengo el modulo que fueron invocados
"""
module = GetParams("module")

"""
    Resuelvo catpcha tipo reCaptchav2
"""

def ocr_space_file(filename, overlay=False, api_key='helloworld', engine=1, scale=False, isTable=False, language='eng', request_func=None):
    if request_func is None:
        request_func = request
    try:
        payload = {'isOverlayRequired': overlay,
                'apikey': api_key,
                'language': language,
                'scale': scale,
                'isTable': isTable,
                'OCREngine': engine,
                }
        with open(filename, 'rb') as f:
            r = request_func('POST', 'https://api.ocr.space/parse/image',
                            files={filename: f},
                            data=payload,
                            verify=False
                            )
        return r.json()
    except Exception as e:
        PrintException()
        raise e
    
def extract_line_text(json_data, res):
    """Extrae datos específicos del JSON según el valor de 'res'.
    :param json_data: The JSON data as a Python dictionary
    :param res: A string indicating which type of data to extract
    :return: A list containing the extracted data.        
    """
    try:
        data = []
        if res == "LineText":
            for parsed_result in json_data['ParsedResults']:
                for line in parsed_result['TextOverlay']['Lines']:
                    data.append(line['LineText'])
        elif res == "WordText":
            for parsed_result in json_data['ParsedResults']:
                for line in parsed_result['TextOverlay']['Lines']:
                    for word in line['Words']:
                        data.append(word['WordText'])
        elif res == "ParsedText":
            for parsed_result in json_data['ParsedResults']:
                 #parsed_result.replace('\t', '').replace('\r\n', '')
                 data.append(parsed_result['ParsedText'].replace('\t', '').replace('\r\n', '').replace('\n', ''))
        return data
    except Exception as e:
        PrintException()
        raise e

    
if module == "GetOCR":
    File = GetParams("File")
    Key = GetParams("key")
    var_ = GetParams("result")
    ocr = GetParams("engine")
    lang = GetParams("lang")
    xScale = GetParams("scale")
    xTable = GetParams("table")
    res = GetParams("res")
    if ocr:
  
        data = ocr_space_file(File,overlay=True, api_key=Key, engine=ocr, scale=xScale, isTable=xTable, language=lang, request_func=request)
        
    else:

        data = ocr_space_file(File,overlay=True, api_key=Key, request_func=request)
    if res:
         data = extract_line_text(data, res)
    try:
        SetVar( var_,  data)
    except Exception as e:
        raise Exception(e)
