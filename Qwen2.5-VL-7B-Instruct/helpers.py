import json
from copy import deepcopy
from configs import cfg
from model import model, processor
from prompts import system_prompt, user_prompt
from qwen_vl_utils import process_vision_info


def get_template_messages(sample, img_dir=cfg.img_dir):
    img_path = f"{img_dir}/{sample['image']}"
    ocr_text = "\n".join(sample["text"])
    complete_user_prompt = user_prompt.format(ocr_text)
    return [    
        {
            "role": "user",
            "content": [
                {"type": "image", "image": img_path},
                {"type": "text", "text": system_prompt + complete_user_prompt}
            ]
        }
    ]

# test_sample = test_json[42]
# test_msg = get_template_messages(test_sample)
# print(json.dumps(test_msg, indent=2, ensure_ascii=False))

def get_generated_obj(messages):
    # Preparation for inference
    text = processor.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True
    )
    
    image_inputs, video_inputs = process_vision_info(messages)
    inputs = processor(
        text=[text],
        images=image_inputs,
        videos=video_inputs,
        padding=True,
        return_tensors="pt",
    )
    inputs = inputs.to("cuda")
    
    # Inference: Generation of the output
    generated_ids = model.generate(**inputs, max_new_tokens=1024)
    generated_ids_trimmed = [
        out_ids[len(in_ids) :] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
    ]
    output_texts = processor.batch_decode(
        generated_ids_trimmed, skip_special_tokens=True, clean_up_tokenization_spaces=False
    )

    output_obj = json.loads(output_texts[0])
    return output_obj

# test_gen = get_generated_obj(test_msg)
# print(json.dumps(test_gen, indent=2, ensure_ascii=False))


def get_predicted_sample(sample, generated_obj):
    sample = deepcopy(sample)
    sample["prediction"] = generated_obj
    return sample

# predicted_sample = get_predicted_sample(test_sample, test_gen)
# print(json.dumps(predicted_sample, indent=2, ensure_ascii=False))


def safely_process_sample(sample, max_retries=5):
    messages = get_template_messages(sample)
    for attempt in range(1, max_retries + 1):
        try:
            generated_obj = get_generated_obj(messages)
            return get_predicted_sample(sample, generated_obj)
        except Exception as e:
            print(f"Attempt {attempt}/{max_retries} failed: {e}")
            if attempt >= max_retries:
                print(f"Failed to process sample after {max_retries} attempts")
                raise e

# test_processed = safely_process_sample(test_sample)
# print(json.dumps(test_processed, indent=2, ensure_ascii=False))