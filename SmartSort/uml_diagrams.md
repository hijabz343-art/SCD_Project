# SmartSort File Organizer UML Diagrams

Below are the highly professional UML diagrams documenting the architecture and process models for the SmartSort project. All diagrams strictly follow 90-degree orthogonal line bends and use a dark theme explicitly designed with white lines and text for perfect visibility on black backgrounds.

## 1. Use Case Diagram

This diagram outlines the primary interactions between the User and the SmartSort system. It is stylized to match the professional color scheme of standard UML modeling tools.

```mermaid
%%{init: {"theme": "base", "themeVariables": { "lineColor": "#000000", "textColor": "#000000", "primaryTextColor": "#000000", "clusterBkg": "#ffffff", "clusterBorder": "#000000" }, "flowchart": {"curve": "step"}}}%%
flowchart LR
    User(("👤 User"))
    
    subgraph System["SmartSort Application"]
        UC1(["Select Folder"])
        UC2(["Scan & Preview Files"])
        UC3(["Apply Organization"])
        UC4(["Undo Last Operation"])
        UC5(["Find Duplicates"])
        UC6(["Manage Custom Rules"])
        UC7(["Export Activity Log"])
        UC8(["Log Operations"])
        UC9(["Apply Exclusions"])
        UC10(["Evaluate Rules"])
    end
    
    User --> UC1
    User --> UC2
    User --> UC3
    User --> UC4
    User --> UC5
    User --> UC6
    User --> UC7
    
    UC3 -.->|includes| UC8
    UC2 -.->|includes| UC9
    UC2 -.->|includes| UC10

    classDef usecase fill:#ffffff,stroke:#000000,stroke-width:2px,color:#000000;
    classDef actor fill:#ffffff,stroke:#000000,stroke-width:2px,color:#000000;
    
    class UC1,UC2,UC3,UC4,UC5,UC6,UC7,UC8,UC9,UC10 usecase;
    class User actor;
```

## 2. Class Diagram

This diagram displays the object-oriented structure of the application, including the GUI and core modules.

```mermaid
%%{init: {"theme": "dark", "themeVariables": {"lineColor": "#ffffff", "textColor": "#ffffff", "primaryTextColor": "#ffffff"}, "class": {"curve": "step"}, "flowchart": {"curve": "step"}}}%%
classDiagram
    class SmartSortApp {
        -String selected_folder
        -List current_plan
        +browse_folder()
        +scan_and_preview()
        +apply_changes()
        +undo_last()
        +find_dupes()
        +open_rules_window()
        +export_log()
    }

    class RulesWindow {
        +save_rules()
    }

    class ConfigManager {
        -Dict config
        +load_config() Dict
        +save_config(config_data)
        +get(key, default)
    }

    class FileOperation {
        -List history
        -String log_file
        +move_file(src, dest) bool
        +undo_last_operation(batch_size) int
        +export_log(format, dest_path)
        -save_history()
    }

    class Organizer {
        -Dict categories
        -Dict size_thresholds
        +categorize_by_extension(file_path) String
        +categorize_by_date(file_path) String
        +categorize_by_size(file_path) String
        +plan_organization(files, base_dir, method) List
    }

    class RuleEngine {
        -List rules
        +apply_rules(file_path) String
    }

    class Scanner {
        <<module>>
        +scan_directory(directory, exclusions) List
    }

    class DuplicateFinder {
        <<module>>
        +find_duplicates(files) List~List~
    }

    SmartSortApp *-- ConfigManager : owns
    SmartSortApp *-- FileOperation : owns
    SmartSortApp ..> Scanner : uses
    SmartSortApp ..> DuplicateFinder : uses
    SmartSortApp *-- RulesWindow : creates
    SmartSortApp ..> Organizer : instantiates
    Organizer *-- RuleEngine : owns
```

## 3. Sequence Diagram (Scan & Apply Process)

This sequence diagram illustrates the workflow when a user scans a folder and confirms the movement of files.

```mermaid
%%{init: {"theme": "dark", "themeVariables": {"actorBorder": "#ffffff", "actorTextColor": "#ffffff", "signalColor": "#ffffff", "signalTextColor": "#ffffff", "noteBorderColor": "#ffffff", "noteTextColor": "#ffffff", "activationBorderColor": "#ffffff", "textColor": "#ffffff"}}}%%
sequenceDiagram
    actor User
    participant GUI as SmartSortApp
    participant Scanner
    participant Org as Organizer
    participant Rules as RuleEngine
    participant FileOp as FileOperation

    User->>GUI: Clicks "Scan & Preview"
    activate GUI
    
    GUI->>Scanner: scan_directory(folder, exclusions)
    activate Scanner
    Scanner-->>GUI: Returns List of Files
    deactivate Scanner
    
    GUI->>Org: plan_organization(files, method)
    activate Org
    loop For each file
        Org->>Rules: apply_rules(file)
        activate Rules
        alt Rule Matches
            Rules-->>Org: Return Custom Destination
        else No Rule Match
            Rules-->>Org: Return None
            Org->>Org: categorize by method (Extension/Date/Size)
        end
        deactivate Rules
    end
    Org-->>GUI: Returns Current Plan (src, dest)
    deactivate Org
    
    GUI-->>User: Displays Dry-Run Preview
    deactivate GUI
    
    User->>GUI: Clicks "Apply Changes"
    activate GUI
    loop For each operation in plan
        GUI->>FileOp: move_file(src, dest)
        activate FileOp
        FileOp->>FileOp: Execute OS move
        FileOp->>FileOp: Save to Activity History
        FileOp-->>GUI: Return Success/Error
        deactivate FileOp
    end
    GUI-->>User: Displays Summary Dialog
    deactivate GUI
```

## 4. Activity Diagram

This diagram maps the step-by-step logic and decision-making process. By utilizing a rigid flowchart structure, it perfectly guarantees 90-degree corner routing.

```mermaid
%%{init: {"theme": "dark", "themeVariables": {"lineColor": "#ffffff", "textColor": "#ffffff", "primaryTextColor": "#ffffff"}, "flowchart": {"curve": "step"}}}%%
graph TD
    Start((Start)) --> SelectFolder[Select Folder]
    SelectFolder --> ReadConfig[Read Configuration]
    ReadConfig --> ScanDirectory[Scan Directory]
    ScanDirectory --> ApplyExclusions[Apply Exclusions]
    
    ApplyExclusions --> LoopStart{More files?}
    
    LoopStart -->|Yes| CheckRules{Rule Matches?}
    CheckRules -->|Yes| SetRuleDest[Set Destination via Rule]
    CheckRules -->|No| CheckMethod{Sorting Method}
    
    CheckMethod -->|Extension| ByExtension[Categorize by Extension]
    CheckMethod -->|Date| ByDate[Categorize by Date]
    CheckMethod -->|Size| BySize[Categorize by Size]
    
    SetRuleDest --> LoopStart
    ByExtension --> LoopStart
    ByDate --> LoopStart
    BySize --> LoopStart
    
    LoopStart -->|No| DisplayPreview[Display Dry-Run Preview]
    DisplayPreview --> WaitUserDecision{User Approves?}
    
    WaitUserDecision -->|No| Cancel[Cancel Operation]
    Cancel --> End((End))
    
    WaitUserDecision -->|Yes| MoveLoop{More files to move?}
    MoveLoop -->|Yes| MoveFile[Execute OS Move]
    
    MoveFile --> Success{Success?}
    Success -->|Yes| RecordActivity[Record in History]
    Success -->|No| LogError[Log Error]
    
    RecordActivity --> MoveLoop
    LogError --> MoveLoop
    
    MoveLoop -->|No| DisplaySummary[Display Summary]
    DisplaySummary --> End
```

## 5. ERD (Entity Relationship Diagram)

This ERD models the conceptual data relationships stored within `config.json` and `activity_log.json`.

```mermaid
%%{init: {"theme": "dark", "themeVariables": {"lineColor": "#ffffff", "textColor": "#ffffff", "primaryTextColor": "#ffffff"}}}%%
erDiagram
    CONFIG {
        list exclusions
        dictionary categories
        dictionary size_thresholds
    }
    
    RULE {
        string name
        string condition
        string value
        string destination
    }
    
    ACTIVITY_LOG_ENTRY {
        string timestamp
        string src_path
        string dest_path
        string action
    }

    CONFIG ||--o{ RULE : contains
    ACTIVITY_LOG_ENTRY }o--|| SMART_SORT_APP : generated_by
```
