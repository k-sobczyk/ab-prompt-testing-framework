"""Knowledge Base Creator Page - CSV Batch Processing.

Processes CSV files to generate KB snippets for each row.
"""

import asyncio
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from app.lib.common.constants import CSV_ERROR_COLUMN, CSV_OUTPUT_COLUMN_DEFAULT, DEFAULT_BATCH_SIZE
from app.lib.common.validators import validate_csv_batch_input, validate_csv_file
from app.lib.kb_csv_processor import CSVProcessor
from app.lib.prompts.kb_system_prompt import KB_SYSTEM_PROMPT
from app.web.shared.config import init_session_state


def load_default_prompt():
    """Load default system prompt from Python module."""
    return KB_SYSTEM_PROMPT


def main():  # noqa: C901
    """KB Creator page - CSV batch processing."""
    st.set_page_config(page_title='KB Creator - CSV Batch', page_icon='📝', layout='wide')

    # Initialize session state
    init_session_state()

    st.title('📝 Knowledge Base Creator - CSV Batch Processing')
    st.markdown("""
    Upload a CSV file and automatically generate KB snippets for each row.
    The app will add a new column with generated snippets to your CSV.
    """)

    # Sidebar for settings and info
    with st.sidebar:
        st.markdown('---')
        st.subheader('⚙️ Settings')

        # Temperature slider
        temperature = st.slider(
            'Temperature',
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.1,
            help='Lower value = more deterministic results',
        )

        # Batch size
        batch_size = st.number_input(
            'Batch size',
            min_value=1,
            max_value=10,
            value=DEFAULT_BATCH_SIZE,
            help='Number of rows to process in parallel (higher = faster but more API load)',
        )

        st.markdown('---')

        # Display model info
        st.markdown('### 🤖 AI Model')
        st.info("""
        **Generation Model:**
        Gemini 2.5 Flash
        _(thinking_budget: 0)_
        """)

        st.markdown('---')

        # Tips
        st.info("""
        **Tips:**
        - CSV max: 10,000 rows, 10 MB
        - Process 5 rows in parallel by default
        - Failed rows can be retried
        - Results include error details
        """)

    # Main content area
    st.markdown('### Step 1: Upload CSV File')

    uploaded_file = st.file_uploader(
        'Choose a CSV file',
        type=['csv'],
        help='Upload a CSV file with business text in one of the columns. Max 10MB, 10,000 rows.',
    )

    if uploaded_file:
        # Validate file
        file_errors, file_warnings = validate_csv_file(uploaded_file)

        if file_errors:
            for err in file_errors:
                st.error(f'❌ {err}')
            return

        if file_warnings:
            for warn in file_warnings:
                st.warning(f'⚠️ {warn}')

        try:
            # Load CSV
            df = pd.read_csv(uploaded_file)
            st.session_state.csv_df = df
            st.session_state.csv_filename = uploaded_file.name

            # Preview
            st.markdown('### Step 2: Preview Data')
            st.dataframe(df.head(10), use_container_width=True)
            st.caption(f'📊 Total rows: {len(df):,} | Columns: {len(df.columns)}')

            # Column selection
            st.markdown('### Step 3: Configure Processing')

            col1, col2 = st.columns(2)

            with col1:
                text_column = st.selectbox(
                    'Select column containing text to process:',
                    options=df.columns.tolist(),
                    help='Choose the column that contains the business text to convert into KB snippets',
                )

            with col2:
                output_column = st.text_input(
                    'Output column name:', value=CSV_OUTPUT_COLUMN_DEFAULT, help='Name for the new column with snippets'
                )

            # Validate selection
            if text_column:
                errors, warnings = validate_csv_batch_input(df, text_column)

                if errors:
                    for err in errors:
                        st.error(f'❌ {err}')
                    return

                if warnings:
                    for warn in warnings:
                        st.warning(f'⚠️ {warn}')

            # System prompt customization
            with st.expander('🎨 Edit System Prompt (Advanced)'):
                default_prompt = st.session_state.get('kb_system_prompt', load_default_prompt())
                system_prompt = st.text_area(
                    'System Prompt:',
                    value=default_prompt,
                    height=200,
                    help='Custom system prompt for KB generation (optional)',
                )

            # Process button
            st.markdown('### Step 4: Process CSV')

            col1, col2, col3 = st.columns([2, 1, 1])

            with col1:
                process_btn = st.button(
                    f'🚀 Process {len(df):,} Rows',
                    type='primary',
                    use_container_width=True,
                    disabled=not text_column,
                )

            # Process CSV
            if process_btn:
                try:
                    processor = CSVProcessor()

                    # Progress tracking
                    progress_bar = st.progress(0, text='Starting processing...')

                    def update_progress(current: int, total: int):
                        """Update progress bar and status text."""
                        progress = current / total
                        progress_bar.progress(
                            progress, text=f'Processing row {current}/{total}... ({progress * 100:.1f}%)'
                        )

                    # Process CSV
                    with st.spinner('Processing CSV batch...'):
                        result = asyncio.run(
                            processor.process_csv_async(
                                df=df,
                                text_column=text_column,
                                output_column=output_column,
                                error_column=CSV_ERROR_COLUMN,
                                system_prompt=system_prompt if system_prompt else None,
                                temperature=temperature,
                                batch_size=int(batch_size),
                                progress_callback=update_progress,
                            )
                        )

                        # Save result
                        saved_path = processor.save_result(result)

                        # Store in session state
                        st.session_state.batch_result = result
                        st.session_state.batch_saved_path = saved_path
                        st.session_state.batch_text_column = text_column
                        st.session_state.batch_output_column = output_column

                    # Clear progress
                    progress_bar.empty()

                    st.success('✅ Batch processing complete!')
                    st.balloons()

                except Exception as e:
                    st.error(f'❌ Error during batch processing: {str(e)}')
                    import traceback

                    st.code(traceback.format_exc())

            # Display results
            if st.session_state.get('batch_result'):
                result = st.session_state.batch_result

                st.markdown('---')
                st.markdown('## 📊 Results')

                # Statistics
                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    st.metric('Total Rows', f'{result.total_rows:,}')

                with col2:
                    success_color = '🟢' if result.success_rate >= 95 else '🟡' if result.success_rate >= 80 else '🔴'
                    st.metric(
                        'Successful', f'{result.successful_rows:,}', delta=f'{success_color} {result.success_rate:.1f}%'
                    )

                with col3:
                    st.metric('Failed', f'{result.failed_rows:,}')

                with col4:
                    avg_time = result.processing_time / result.total_rows if result.total_rows > 0 else 0
                    st.metric('Time', f'{result.processing_time:.1f}s', delta=f'{avg_time:.2f}s/row')

                # Preview results
                st.markdown('### Preview of Processed Data')
                st.dataframe(result.dataframe.head(20), use_container_width=True)

                # Download section
                st.markdown('### Download Results')

                col1, col2 = st.columns(2)

                with col1:
                    # Download complete CSV
                    csv_data = result.dataframe.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label='💾 Download Complete CSV',
                        data=csv_data,
                        file_name=f'kb_batch_{st.session_state.csv_filename}',
                        mime='text/csv',
                        use_container_width=True,
                    )

                with col2:
                    # Download only snippets column
                    if st.session_state.batch_output_column in result.dataframe.columns:
                        snippets_only = result.dataframe[[st.session_state.batch_output_column]].dropna()
                        snippets_csv = snippets_only.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label='📄 Download Snippets Only',
                            data=snippets_csv,
                            file_name=f'kb_snippets_only_{st.session_state.csv_filename}',
                            mime='text/csv',
                            use_container_width=True,
                        )

                st.info(f'📁 Results saved to: `{st.session_state.batch_saved_path}`')

                # Error details
                if result.errors:
                    st.markdown('---')
                    st.markdown(f'### ❌ Error Details ({len(result.errors)} errors)')

                    with st.expander('View Error Log'):
                        error_df = result.get_errors_dataframe()
                        st.dataframe(error_df, use_container_width=True)

                        # Download errors
                        error_csv = error_df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label='💾 Download Error Log',
                            data=error_csv,
                            file_name='batch_errors.csv',
                            mime='text/csv',
                        )

                    # Retry failed rows
                    col1, col2 = st.columns(2)

                    with col1:
                        if st.button('🔄 Retry Failed Rows', use_container_width=True, type='primary'):
                            try:
                                processor = CSVProcessor()

                                progress_bar = st.progress(0, text='Starting retry...')

                                def update_retry_progress(current: int, total: int):
                                    progress = current / total
                                    progress_bar.progress(progress, text=f'Retrying row {current}/{total}...')

                                with st.spinner('Retrying failed rows...'):
                                    retry_result = asyncio.run(
                                        processor.retry_failed_async(
                                            result=result,
                                            text_column=st.session_state.batch_text_column,
                                            output_column=st.session_state.batch_output_column,
                                            error_column=CSV_ERROR_COLUMN,
                                            system_prompt=system_prompt if system_prompt else None,
                                            temperature=temperature,
                                            batch_size=int(batch_size),
                                            progress_callback=update_retry_progress,
                                        )
                                    )

                                    # Save updated result
                                    saved_path = processor.save_result(retry_result)
                                    st.session_state.batch_result = retry_result
                                    st.session_state.batch_saved_path = saved_path

                                progress_bar.empty()

                                improvement = retry_result.successful_rows - result.successful_rows
                                st.success(
                                    f'✅ Retry complete! Successfully processed {improvement} additional rows. '
                                    f'Total: {retry_result.successful_rows}/{retry_result.total_rows}'
                                )
                                st.rerun()

                            except Exception as e:
                                st.error(f'❌ Error during retry: {str(e)}')

                # Clear results button
                st.markdown('---')
                if st.button('🗑️ Clear Results and Start New', use_container_width=True):
                    # Clear all session state
                    for key in [
                        'batch_result',
                        'batch_saved_path',
                        'csv_df',
                        'csv_filename',
                        'batch_text_column',
                        'batch_output_column',
                    ]:
                        if key in st.session_state:
                            del st.session_state[key]
                    st.rerun()

        except Exception as e:
            st.error(f'❌ Error loading CSV: {str(e)}')
            import traceback

            st.code(traceback.format_exc())

    else:
        # Show instructions when no file uploaded
        st.info('👆 Upload a CSV file to get started')

        st.markdown('### How it works:')
        st.markdown("""
        1. **Upload CSV**: Choose a CSV file with business text in one column
        2. **Preview**: Review your data to ensure it loaded correctly
        3. **Configure**: Select the text column and output column name
        4. **Process**: Click the button to generate KB snippets for all rows
        5. **Download**: Get the complete CSV with the new snippets column

        **Features:**
        - Batch processing with parallel execution (5 rows at a time by default)
        - Real-time progress tracking
        - Automatic error handling - failed rows don't stop the batch
        - Retry failed rows with one click
        - Download complete results or snippets only
        - Cost estimation and warnings
        """)


if __name__ == '__main__':
    main()
