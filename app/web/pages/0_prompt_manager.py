"""Prompt Manager Page - Central hub for managing all prompts."""

import sys
from pathlib import Path

import streamlit as st

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from app.lib.prompts.prompt_manager import PromptManager
from app.lib.prompts.templates import get_ab_templates, get_kb_templates
from app.web.shared.config import init_session_state, render_global_settings_sidebar


def render_active_prompts(manager: PromptManager):  # noqa: C901
    """Render Active Prompts tab."""
    st.markdown('### Active Prompts')
    st.markdown('These are the prompts currently used by KB Creator and AB Testing.')

    st.markdown('---')

    # KB System Prompt
    st.subheader('📚 Knowledge Base System Prompt')
    st.caption('Used by KB Creator to generate Q&A snippets from business documentation.')

    kb_prompt = st.text_area(
        'KB System Prompt:',
        value=st.session_state.get('kb_system_prompt', manager.get_default_prompt('kb')),
        height=250,
        key='active_kb_prompt',
        help='Edit the system prompt for KB snippet generation',
    )

    # Character count
    kb_chars = len(kb_prompt) if kb_prompt else 0
    kb_words = len(kb_prompt.split()) if kb_prompt else 0
    st.caption(f'📊 {kb_chars:,} characters, ~{kb_words:,} words')

    # Validation
    errors, warnings = manager.validate_prompt(kb_prompt or '')
    for err in errors:
        st.error(f'❌ {err}')
    for warn in warnings:
        st.warning(f'⚠️ {warn}')

    # Buttons for KB prompt
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button('💾 Save to Active', key='save_kb_active'):
            st.session_state.kb_system_prompt = kb_prompt
            st.success('✅ KB prompt updated!')

    with col2:
        if st.button('🔄 Reset to Default', key='reset_kb'):
            default = manager.get_default_prompt('kb')
            st.session_state.kb_system_prompt = default
            st.rerun()

    with col3:
        if st.button('📦 Save as Custom', key='save_kb_custom'):
            st.session_state.show_kb_custom_save = True

    # Custom save dialog for KB
    if st.session_state.get('show_kb_custom_save', False):
        with st.expander('Save KB Prompt as Custom', expanded=True):
            custom_name = st.text_input('Prompt Name:', key='kb_custom_name')
            custom_desc = st.text_area('Description:', key='kb_custom_desc', height=80)

            col_a, col_b = st.columns(2)
            with col_a:
                if st.button('Save', key='confirm_kb_save'):
                    if custom_name:
                        try:
                            manager.save_custom_prompt(custom_name, kb_prompt or '', 'kb', custom_desc)
                            st.success(f'✅ Saved "{custom_name}" to custom prompts!')
                            st.session_state.show_kb_custom_save = False
                            st.rerun()
                        except Exception as e:
                            st.error(f'❌ Error: {str(e)}')
                    else:
                        st.error('Please enter a name')
            with col_b:
                if st.button('Cancel', key='cancel_kb_save'):
                    st.session_state.show_kb_custom_save = False
                    st.rerun()

    st.markdown('---')

    # AB Analysis Prompt
    st.subheader('🔬 A/B Test Analysis Prompt')
    st.caption('Used by A/B Testing to analyze and compare test results.')

    ab_prompt = st.text_area(
        'AB Analysis Prompt:',
        value=st.session_state.get('ab_analysis_prompt', manager.get_default_prompt('ab_analysis')),
        height=250,
        key='active_ab_prompt',
        help='Edit the prompt for analyzing A/B test results',
    )

    # Character count
    ab_chars = len(ab_prompt) if ab_prompt else 0
    ab_words = len(ab_prompt.split()) if ab_prompt else 0
    st.caption(f'📊 {ab_chars:,} characters, ~{ab_words:,} words')

    # Validation
    errors, warnings = manager.validate_prompt(ab_prompt or '')
    for err in errors:
        st.error(f'❌ {err}')
    for warn in warnings:
        st.warning(f'⚠️ {warn}')

    # Buttons for AB prompt
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button('💾 Save to Active', key='save_ab_active'):
            st.session_state.ab_analysis_prompt = ab_prompt
            st.success('✅ AB Analysis prompt updated!')

    with col2:
        if st.button('🔄 Reset to Default', key='reset_ab'):
            default = manager.get_default_prompt('ab_analysis')
            st.session_state.ab_analysis_prompt = default
            st.rerun()

    with col3:
        if st.button('📦 Save as Custom', key='save_ab_custom'):
            st.session_state.show_ab_custom_save = True

    # Custom save dialog for AB
    if st.session_state.get('show_ab_custom_save', False):
        with st.expander('Save AB Analysis Prompt as Custom', expanded=True):
            custom_name = st.text_input('Prompt Name:', key='ab_custom_name')
            custom_desc = st.text_area('Description:', key='ab_custom_desc', height=80)

            col_a, col_b = st.columns(2)
            with col_a:
                if st.button('Save', key='confirm_ab_save'):
                    if custom_name:
                        try:
                            manager.save_custom_prompt(custom_name, ab_prompt or '', 'ab', custom_desc)
                            st.success(f'✅ Saved "{custom_name}" to custom prompts!')
                            st.session_state.show_ab_custom_save = False
                            st.rerun()
                        except Exception as e:
                            st.error(f'❌ Error: {str(e)}')
                    else:
                        st.error('Please enter a name')
            with col_b:
                if st.button('Cancel', key='cancel_ab_save'):
                    st.session_state.show_ab_custom_save = False
                    st.rerun()


def render_template_library(manager: PromptManager):
    """Render Template Library tab."""
    st.markdown('### Template Library')
    st.markdown('Start from pre-built templates for common use cases.')

    category = st.selectbox('Select Category:', ['Knowledge Base Creator', 'A/B Testing'], key='template_category')

    st.markdown('---')

    if category == 'Knowledge Base Creator':
        templates = get_kb_templates()

        st.markdown('#### KB Creator Templates')
        for template_id, template_data in templates.items():
            with st.expander(f'📚 {template_data["name"]}'):
                st.markdown(f'**Description:** {template_data["description"]}')

                st.code(template_data['prompt'], language='markdown')

                if st.button('Load Template', key=f'load_kb_{template_id}'):
                    st.session_state.kb_system_prompt = template_data['prompt']
                    st.success(f"✅ Loaded '{template_data['name']}' to active KB prompt!")
                    st.info('💡 Go to "Active Prompts" tab or navigate to KB Creator to use it.')

    else:  # A/B Testing
        templates = get_ab_templates()

        st.markdown('#### A/B Testing Templates')
        for template_id, template_data in templates.items():
            with st.expander(f'🔬 {template_data["name"]}'):
                st.markdown(f'**Description:** {template_data["description"]}')

                col1, col2 = st.columns(2)
                with col1:
                    st.markdown('**Prompt A:**')
                    st.code(template_data['prompt_a'], language='markdown')
                with col2:
                    st.markdown('**Prompt B:**')
                    st.code(template_data['prompt_b'], language='markdown')

                st.markdown('**Test Case:**')
                st.code(template_data['test_case'], language='markdown')

                if st.button('Load Template', key=f'load_ab_{template_id}'):
                    # Store in session state for AB Testing page to use
                    st.session_state.ab_template_prompt_a = template_data['prompt_a']
                    st.session_state.ab_template_prompt_b = template_data['prompt_b']
                    st.session_state.ab_template_test_case = template_data['test_case']
                    st.success(f"✅ Loaded '{template_data['name']}' template!")
                    st.info('💡 Navigate to A/B Testing page to use these prompts.')


def render_custom_prompts(manager: PromptManager):
    """Render Custom Saved Prompts tab."""
    st.markdown('### Custom Saved Prompts')
    st.markdown('Manage your saved custom prompts.')

    # Filter by category
    filter_cat = st.selectbox('Filter by Category:', ['All', 'KB Creator', 'A/B Testing'], key='custom_filter')

    category_map = {'All': None, 'KB Creator': 'kb', 'A/B Testing': 'ab'}
    custom_prompts = manager.list_custom_prompts(category=category_map[filter_cat])

    if not custom_prompts:
        st.info('📭 No custom prompts saved yet. Create one from the "Active Prompts" tab!')
    else:
        st.markdown(f'**Total: {len(custom_prompts)} custom prompts**')

        for prompt_data in custom_prompts:
            name = prompt_data['name']
            category = prompt_data.get('category', 'unknown')
            description = prompt_data.get('description', 'No description')

            with st.expander(f'{"📚" if category == "kb" else "🔬"} {name}'):
                st.markdown(f'**Category:** {"KB Creator" if category == "kb" else "A/B Testing"}')
                st.markdown(f'**Description:** {description}')
                st.markdown(f'**Created:** {prompt_data.get("created_at", "Unknown")[:10]}')

                st.code(prompt_data['content'], language='markdown')

                col1, col2, col3 = st.columns(3)

                with col1:
                    if st.button('Load to Active', key=f'load_{name}'):
                        if category == 'kb':
                            st.session_state.kb_system_prompt = prompt_data['content']
                            st.success('✅ Loaded to active KB prompt!')
                        else:
                            st.session_state.ab_analysis_prompt = prompt_data['content']
                            st.success('✅ Loaded to active AB Analysis prompt!')

                with col2:
                    if st.button('Copy Content', key=f'copy_{name}'):
                        st.code(prompt_data['content'])
                        st.info('💡 Content displayed above - copy manually')

                with col3:
                    if st.button('❌ Delete', key=f'delete_{name}'):
                        if manager.delete_custom_prompt(name):
                            st.success(f'✅ Deleted "{name}"')
                            st.rerun()

    st.markdown('---')

    # Import/Export section
    st.subheader('📤 Import / Export')

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('**Export All Prompts:**')
        if st.button('Export to JSON'):
            json_export = manager.export_prompts()
            st.download_button(
                '💾 Download JSON',
                data=json_export,
                file_name='custom_prompts.json',
                mime='application/json',
            )

    with col2:
        st.markdown('**Import Prompts:**')
        uploaded_file = st.file_uploader('Upload JSON file:', type=['json'], key='import_prompts')

        if uploaded_file:
            json_data = uploaded_file.read().decode('utf-8')

            merge_option = st.checkbox('Merge with existing (instead of replace)', value=True)

            if st.button('Import'):
                try:
                    count = manager.import_prompts(json_data, merge=merge_option)
                    st.success(f'✅ Imported {count} prompts!')
                    st.rerun()
                except Exception as e:
                    st.error(f'❌ Import failed: {str(e)}')


def main():
    """Prompt Manager page main function."""
    st.set_page_config(page_title='Prompt Manager', page_icon='📝', layout='wide')

    # Initialize session state
    init_session_state()

    # Initialize Prompt Manager
    manager = PromptManager()

    # Sidebar
    with st.sidebar:
        render_global_settings_sidebar()

        st.markdown('---')
        st.markdown('### 🧭 Quick Navigation')
        if st.button('🔬 A/B Testing', use_container_width=True):
            st.switch_page('pages/1_ab_testing.py')
        if st.button('📚 KB Creator', use_container_width=True):
            st.switch_page('pages/2_kb_creator.py')
        if st.button('🏠 Back to Home', use_container_width=True):
            st.switch_page('streamlit_app.py')

    # Main content
    st.title('📝 Prompt Manager')
    st.markdown("""
    Central hub for managing all prompts used across the framework.
    Edit active prompts, load templates, or save your own custom prompts.
    """)

    # Tabs
    tabs = st.tabs(['Active Prompts', 'Template Library', 'Custom Saved'])

    with tabs[0]:
        render_active_prompts(manager)

    with tabs[1]:
        render_template_library(manager)

    with tabs[2]:
        render_custom_prompts(manager)

    # Footer
    st.markdown('---')
    st.markdown(
        """
    <div style='text-align: center; color: #666;'>
        <p>💡 <strong>Tip:</strong> Changes to active prompts are saved in your session and used by KB Creator and A/B Testing</p>
    </div>
    """,
        unsafe_allow_html=True,
    )


if __name__ == '__main__':
    main()
