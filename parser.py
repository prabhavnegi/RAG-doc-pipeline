import sec_parser as sp
from sec_downloader import Downloader
import sec_parser as sp
from sec_parser.processing_steps import TopSectionManagerFor10Q, IndividualSemanticElementExtractor, TopSectionTitleCheck
from pathlib import Path

base_path = Path("data/bronze")
print(dir(sp))
def without_10q_related_steps():
    all_steps = sp.Edgar10QParser().get_default_steps()
    
    # Change 1: Remove the TopSectionManagerFor10Q
    steps_without_top_section_manager = [step for step in all_steps if not isinstance(step, TopSectionManagerFor10Q)]
    
    # Change 2: Replace the IndividualSemanticElementExtractor with a new one that has the top section checks removed
    def get_checks_without_top_section_title_check():
        all_checks = sp.Edgar10QParser().get_default_single_element_checks()
        return [check for check in all_checks if not isinstance(check, TopSectionTitleCheck)]
    return [
        IndividualSemanticElementExtractor(get_checks=get_checks_without_top_section_title_check) 
        if isinstance(step, IndividualSemanticElementExtractor) 
        else step
        for step in steps_without_top_section_manager
    ]

if __name__ == "__main__":
    print(str(sp.Edgar10QParser()))
    parser = sp.Edgar10QParser(get_steps=without_10q_related_steps)
    file_path = sorted(base_path.rglob("*.html"))[0]
    file = file_path.read_text(encoding="utf-8", errors="ignore")
    elements: list = parser.parse(file)
    tree: sp.SemanticTree = sp.TreeBuilder().build(elements)
    demo = sp.render(tree)
    print(demo)