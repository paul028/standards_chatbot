import boto3

bedrockRuntimeClient = boto3.client('bedrock-runtime', region_name="us-east-1")


def check_bedrock_guardrail(bedrockRuntimeClient, 
                            guardrail_id: str, 
                            guardrail_version: str, 
                            input_text: str,
                            SOURCE: str = 'INPUT') -> dict:
    """
    Calls bedrockRuntimeClient.apply_guardrail and processes the response.

    Args:
        bedrockRuntimeClient: The initialized Bedrock Runtime client.
        guardrail_id (str): The ID of the guardrail to apply.
        guardrail_version (str): The version of the guardrail to use.
        input_text (str): The input text to be checked by the guardrail.
        SOURCE (str): The source of the text, default is 'INPUT'.
    Returns:
        dict: A dictionary containing the assessment result.
              If not blocked: {'status': 'not_blocked', 'input_text': str}
              If blocked: {'status': 'blocked', 'reason': str, 'assessments': list, 'output_text': str}
    """
    try:
        response = bedrockRuntimeClient.apply_guardrail(
            guardrailIdentifier=guardrail_id,
            guardrailVersion=guardrail_version,
            source=SOURCE,
            content=[{"text": {"text": input_text}}]
        )

        # Check the 'action' field in the response
        if response.get('action') == 'NONE':
            # The prompt was not blocked
            return {
                'status': 'not_blocked',
                'input_text': input_text
            }
        elif response.get('action') == 'GUARDRAIL_INTERVENED':
            # The prompt was blocked
            reason = response.get('actionReason', 'Unknown reason')
            outputs = response.get('outputs', [])
            assessments = response.get('assessments', [])

            # Extract specific filter details if available
            filter_details = []
            for assessment in assessments:
                if 'contentPolicy' in assessment and 'filters' in assessment['contentPolicy']:
                    for f in assessment['contentPolicy']['filters']:
                        filter_details.append({
                            'type': f.get('type'),
                            'confidence': f.get('confidence'),
                            'filterStrength': f.get('filterStrength'),
                            'action': f.get('action'),
                            'detected': f.get('detected')
                        })
            
            # For simplicity, if there's an output text from the guardrail, take the first one.
            # In real applications, you might want to handle multiple outputs or specific output types.
            output_text = outputs[0]['text'] if outputs and 'text' in outputs[0] else 'No specific output text provided by guardrail.'

            return {
                'status': 'blocked',
                'reason': reason,
                'assessments': filter_details, # Return the extracted filter details
                'output_text': output_text
            }
        else:
            # Handle unexpected actions
            return {
                'status': 'unknown_action',
                'action': response.get('action'),
                'response': response # Return full response for debugging unexpected cases
            }

    except Exception as e:
        # Handle any exceptions during the API call
        print(f"An error occurred: {e}")
        return {
            'status': 'error',
            'message': str(e)
        }