import boto3
import uuid
import os
import json

def lambda_handler(event, context):
    # Entrada (json)
    print(event)
    tenant_id = event['body']['tenant_id']
    texto = event['body']['texto']
    nombre_tabla = os.environ["TABLE_NAME"]
    nombre_bucket = os.environ["BUCKET_NAME"]
    
    # Proceso
    uuidv1 = str(uuid.uuid1())
    comentario = {
        'tenant_id': tenant_id,
        'uuid': uuidv1,
        'detalle': {
          'texto': texto
        }
    }
    
    # Guardar en DynamoDB
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table(nombre_tabla)
    response_dynamo = table.put_item(Item=comentario)
    
    # Guardar en S3 (Ingesta Push)
    s3 = boto3.client('s3')
    nombre_archivo = f"{tenant_id}/{uuidv1}.json"
    
    try:
        response_s3 = s3.put_object(
            Bucket=nombre_bucket,
            Key=nombre_archivo,
            Body=json.dumps(comentario, indent=2),
            ContentType='application/json'
        )
        print(f"Archivo guardado en S3: {nombre_archivo}")
    except Exception as e:
        print(f"Error al guardar en S3: {str(e)}")
        response_s3 = {"error": str(e)}
    
    # Salida (json)
    print(comentario)
    return {
        'statusCode': 200,
        'comentario': comentario,
        'response_dynamodb': response_dynamo,
        'response_s3': response_s3,
        's3_location': f"s3://{nombre_bucket}/{nombre_archivo}"
    }