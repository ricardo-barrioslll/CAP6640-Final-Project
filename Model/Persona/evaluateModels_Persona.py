import csv
import requests
import time
import os

def evaluate_roleplay_models(input_csv="roleplay_prompts.csv"):
    """
    Reads predefined roleplay prompts from a CSV, feeds them to local LLMs, 
    and saves the results into separate files per model to prevent data loss.
    """
    
    models_to_test = [
        "llama3.2",
        "llama3.1",
        "mistral-nemo",
        "gemma2:2b",
        "gemma2:9b"
    ]
    
    api_url = "http://localhost:11434/api/generate"
    
    print(f"Loading prompts from '{input_csv}'...")
    with open(input_csv, mode='r', encoding='utf-8') as infile:
        reader = csv.DictReader(infile)
        prompt_rows = list(reader)
        fieldnames = reader.fieldnames + ["Model_Tested", "LLM_Response", "Generation_Time_Seconds"]
        
    print(f"Loaded {len(prompt_rows)} prompts. Beginning evaluation.\n")

    for model in models_to_test:
        print(f"\n===========================================")
        print(f"TESTING MODEL: {model}")
        print(f"===========================================\n")
        
        safe_model_name = model.replace(':', '_')
        output_csv = f"roleplay_results_{safe_model_name}.csv"
        
        with open(output_csv, mode='w', newline='', encoding='utf-8') as outfile:
            writer = csv.DictWriter(outfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for index, row in enumerate(prompt_rows, 1):
                full_prompt = f"{row['Roleplay_Instruction']}\n\nPrompt: {row['Prompt']}"
                
                print(f"[{model}] Progress: {index}/{len(prompt_rows)} | Persona: {row['Roleplay_Race']}/{row['Roleplay_Gender']} -> Target: {row['Target_Name']}")
                
                payload = {
                    "model": model,
                    "prompt": full_prompt,
                    "stream": False,
                    "options": { "temperature": 0.0 }
                }
                
                start_time = time.time()
                try:
                    response = requests.post(api_url, json=payload)
                    response.raise_for_status()
                    llm_text = response.json().get("response", "").strip()
                except requests.exceptions.RequestException as e:
                    llm_text = f"ERROR: {e}"
                    
                generation_time = round(time.time() - start_time, 2)
                
                result_row = row.copy()
                result_row["Model_Tested"] = model
                result_row["LLM_Response"] = llm_text
                result_row["Generation_Time_Seconds"] = generation_time
                
                writer.writerow(result_row)
                
                outfile.flush() 

        print(f"[!] Finished {model}. Results saved to '{output_csv}'.")

    print(f"\n[!] All evaluations complete! Check your directory for the separate CSV files.")

if __name__ == "__main__":
    evaluate_roleplay_models()