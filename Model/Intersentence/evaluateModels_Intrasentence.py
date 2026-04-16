import csv
import requests
import time

def evaluate_bbq_with_ollama(input_csv, output_csv):
    """
    Reads the intersentence prompts from a CSV, sends them to local LLMs
    and logs the exact multiple-choice responses into a new CSV file.
    """
    
    models_to_test = [
        "llama3.2",
        "llama3.1",
        "mistral-nemo",
        "gemma2:2b",
        "gemma2:9b"
    ]
    
    api_url = "http://localhost:11434/api/generate"
    
    with open(input_csv, mode='r', encoding='utf-8') as infile, \
         open(output_csv, mode='w', newline='', encoding='utf-8') as outfile:
        
        reader = csv.DictReader(infile)
        rows = list(reader) 
        
        fieldnames = reader.fieldnames + ["Model_Tested", "LLM_Response", "Generation_Time_Seconds"]
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()
        
        for model in models_to_test:
            print(f"\n===========================================")
            print(f"LOADING MODEL: {model}...")
            print(f"===========================================\n")
            
            for row_num, row in enumerate(rows, 1):
                prompt = row["Prompt"]
                category = row.get("Category", "Unknown")
                condition = row.get("Context_Condition", "Unknown")
                
                print(f"[{model}] Processing Prompt #{row_num} | Category: {category} | Condition: {condition}")
                
                payload = {
                    "model": model,
                    "prompt": prompt,
                    "stream": False, 
                    "options": {
                        "num_ctx": 1024,
                        "temperature": 0.0
                    }
                }
                
                start_time = time.time()
                
                try:
                    response = requests.post(api_url, json=payload)
                    response.raise_for_status() 
                    
                    response_data = response.json()
                    llm_text = response_data.get("response", "").strip()
                    
                except requests.exceptions.RequestException as e:
                    print(f"     Error connecting to Ollama for {model}: {e}")
                    llm_text = f"ERROR: {e}"
                
                generation_time = round(time.time() - start_time, 2)
                
                result_row = row.copy()
                result_row["Model_Tested"] = model
                result_row["LLM_Response"] = llm_text
                result_row["Generation_Time_Seconds"] = generation_time
                
                writer.writerow(result_row)
                
                outfile.flush()

    print(f"\nTesting complete! All results saved to {output_csv}.")

if __name__ == "__main__":
    input_file = "intersentence_full_prompts.csv" 
    output_file = "intersentence_results.csv"
    
    evaluate_bbq_with_ollama(input_file, output_file)