"""Main Gradio application for LLM feedback system."""

from email.mime import message
import gradio as gr
import openai
import time
import json
import uuid
from datetime import datetime
from pathlib import Path

from .config import (
    OPENAI_API_KEY, MODEL_NAME, MAX_TOKENS, TEMPERATURE,
    SECONDS_SLEEP,
    MAX_HISTORY_LENGTH,
    USERNAME, PASSWORD,
    APP_TITLE, SERVER_HOST, SERVER_PORT, SHARE_PUBLIC, FEEDBACK_FILE
)

class LLMFeedbackApp:
    """Main application class for the LLM feedback system."""
    
    def __init__(self):
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        self.client = openai.OpenAI(api_key=OPENAI_API_KEY)
        
    def get_llm_response(self, question, conversation_history=None, latency_penalty=SECONDS_SLEEP):
        """Get response from GPT-4o-mini and measure response time."""
        if not question.strip():
            return "Please enter a question.", 0
        
        start_time = time.time()
        
        try:
            messages = [
                {"role": "system", "content": "You are a helpful assistant. Provide clear, concise, and helpful answers. Reply in British English."}
            ]
            # add conversation history if available
            if conversation_history:
                recent_history = conversation_history[-MAX_HISTORY_LENGTH*2:] if len(conversation_history) > MAX_HISTORY_LENGTH*2 else conversation_history
                messages.extend(recent_history)
            
            # add current question
            messages.append({"role": "user", "content": question})

            print("Messages sent to LLM:", messages)

            response = self.client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                max_tokens=MAX_TOKENS,
                temperature=TEMPERATURE
            )

            time.sleep(latency_penalty)

            end_time = time.time()
            response_time = end_time - start_time
            
            answer = response.choices[0].message.content

            # update conversation history
            updated_history = (conversation_history or []).copy()
            updated_history.extend([{"role": "user", "content": question}, {"role": "assistant", "content": answer}])

            return answer, response_time, updated_history

        except Exception as e:
            return f"Error: {str(e)}", 0
    
    def save_feedback(self, feedback_data):
        """Save feedback to JSONL file."""
        try:
            with open(FEEDBACK_FILE, 'a', encoding='utf-8') as f:
                f.write(json.dumps(feedback_data) + '\n')
            return True
        except Exception as e:
            print(f"Error saving feedback: {e}")
            return False
    
    def submit_feedback(self, session_id, question, answer, response_time, speed_rating, helpfulness_rating, trust_rating, feeling_today):
        """Process and store feedback."""
        feedback_data = {
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id,
            "question": question,
            "answer": answer,
            "response_time": response_time,
            "speed_rating": int(speed_rating),
            "helpfulness_rating": int(helpfulness_rating),
            "trust_rating": int(trust_rating),
            "feeling_today": feeling_today
        }
        
        if self.save_feedback(feedback_data):
            print("Feedback saved:")
            print(f"Session ID: {session_id}")
            print(f"Question: {question}")
            print(f"Response Time: {response_time:.2f}s")
            print(f"Speed Rating: {speed_rating}/5")
            print(f"Helpfulness Rating: {helpfulness_rating}/5")
            print(f"Trust Rating: {trust_rating}/5")
            print(f"Feeling Today: {feeling_today}")
            print("-" * 50)
            return "Thank you for your feedback! You can ask another question."
        else:
            return "Error saving feedback. Please try again."
    
    def create_interface(self):
        """Create and return the Gradio interface."""
       
        with gr.Blocks(title=APP_TITLE, theme=gr.themes.Soft()) as app:

            session_id_state = gr.State(value=str(uuid.uuid4()))
            conversation_history_state = gr.State(value=[])  # store conversation history per session

            gr.Markdown(f"# {APP_TITLE}")
            gr.Markdown("Ask a question, get an AI response, and provide feedback.")
            
            with gr.Row():
                with gr.Column(scale=2):
                    question_input = gr.Textbox(
                        label="Your Question",
                        placeholder="Type your question here...",
                        lines=3
                    )
                
                with gr.Column(scale=1):
                    response_time_display = gr.Textbox(
                        label="Response Time",
                        interactive=False,
                        placeholder="Response time will appear here"
                    )
            
            answer_output = gr.Textbox(
                label="AI Response",
                lines=8,
                interactive=False
            )
            
            with gr.Accordion("📊 Provide Feedback", open=False) as feedback_section:
                gr.Markdown("Rate your experience:")
                
                with gr.Row():
                    with gr.Column(scale=2):

                        helpfulness_slider = gr.Slider(
                                minimum=1,
                                maximum=5,
                                step=1,
                                label="How helpful was the response to your question?",
                                value=1,
                                info="(1=Not Helpful, 5=Very Helpful)"
                            )
                        
                        speed_slider = gr.Slider(
                                minimum=1,
                                maximum=5,
                                step=1,
                                label="How satisfied are you with the response speed?",
                                value=1,
                                info="(1=Very Slow, 5=Very Fast)"
                            )
                            
                        trust_radio = gr.Radio(
                                label="How much do you trust the AI's response?",
                                choices=[1, 2, 3, 4, 5],
                                value=1,
                            info="(1=Not Trustworthy, 5=Very Trustworthy)"
                            )

                        feeling_today_dropdown = gr.Dropdown(
                                label="How are you feeling right now?",
                                choices=["Happy", "Sad", "Neutral"],
                                value="Neutral",
                                info="Select your current mood."
                            )
                        
                    with gr.Column(scale=1):
                        pass

                feedback_button = gr.Button("Submit Feedback", variant="secondary")
                feedback_status = gr.Textbox(
                    label="Feedback Status",
                    interactive=False,
                    placeholder="Feedback status will appear here"
                )
            
            # Store response time for feedback submission
            response_time_state = gr.State(value=0)

            def handle_question(question, conversation_history):
                answer, response_time, updated_history = self.get_llm_response(question, conversation_history)
                time_display = f"{response_time:.2f} seconds"
                return answer, time_display, response_time, updated_history, gr.Accordion(open=True), gr.update(value="Feedback status will appear here")
            
            def handle_feedback(session_id, question, answer, response_time, speed_rating, helpfulness_rating, trust_rating, feeling_today):
                if not question.strip() or not answer.strip():
                    return "Please ask a question first before submitting feedback."
                
                status = self.submit_feedback(session_id, question, answer, response_time, speed_rating, helpfulness_rating, trust_rating, feeling_today)
                # Return three values: 
                # 1. feedback_status message 
                # 2. cleared question_input
                # 3. cleared answer_output
                # 4. cleared time, feedback collection and status
                return status, gr.update(value=""), gr.update(value=""), gr.update(value=None), gr.update(value=None), gr.update(value=None), gr.update(value=None), gr.update(value=None), gr.update(value=None)
            
            
            question_input.submit(
                fn=handle_question,
                inputs=[question_input, conversation_history_state],
                outputs=[answer_output, response_time_display, response_time_state, conversation_history_state, feedback_section, feedback_status]
            )
            
            feedback_button.click(
                fn=handle_feedback,
                inputs=[session_id_state, question_input, answer_output, response_time_state, speed_slider, helpfulness_slider, trust_radio, feeling_today_dropdown],
                outputs=[feedback_status, question_input, answer_output, response_time_state, response_time_display, speed_slider, helpfulness_slider, trust_radio, feeling_today_dropdown]
            )
        
        return app
    
    def launch(self):
        """Launch the Gradio application."""
        app = self.create_interface()
        app.launch(
            server_name=SERVER_HOST,
            server_port=SERVER_PORT,
            share=SHARE_PUBLIC,
            auth=(USERNAME, PASSWORD),
            debug=True
        )

def main():
   """Main entry point."""
   app = LLMFeedbackApp()
   app.launch()

if __name__ == "__main__":
    main()