#!/bin/bash

# DataFin Git Helper Script
# This script provides common Git operations for the DataFin project

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}=== $1 ===${NC}"
}

# Function to check if we're in the right directory
check_directory() {
    if [ ! -f "README.md" ] || [ ! -d "backend" ] || [ ! -d "frontend" ]; then
        print_error "This script must be run from the DataFin project root directory"
        exit 1
    fi
}

# Function to show current status
show_status() {
    print_header "Git Status"
    git status --short
    echo
    print_header "Recent Commits"
    git log --oneline -5
}

# Function to add all changes
add_all() {
    print_header "Adding All Changes"
    git add -A
    print_status "All changes staged for commit"
}

# Function to commit changes
commit_changes() {
    local message="$1"
    if [ -z "$message" ]; then
        print_error "Please provide a commit message"
        echo "Usage: $0 commit \"Your commit message\""
        exit 1
    fi
    
    print_header "Committing Changes"
    git commit -m "$message"
    print_status "Changes committed successfully"
}

# Function to push changes
push_changes() {
    print_header "Pushing Changes"
    git push origin master
    print_status "Changes pushed successfully"
}

# Function to pull latest changes
pull_latest() {
    print_header "Pulling Latest Changes"
    git pull origin master
    print_status "Latest changes pulled successfully"
}

# Function to create a new branch
create_branch() {
    local branch_name="$1"
    if [ -z "$branch_name" ]; then
        print_error "Please provide a branch name"
        echo "Usage: $0 branch \"branch-name\""
        exit 1
    fi
    
    print_header "Creating New Branch"
    git checkout -b "$branch_name"
    print_status "Branch '$branch_name' created and checked out"
}

# Function to switch to a branch
switch_branch() {
    local branch_name="$1"
    if [ -z "$branch_name" ]; then
        print_error "Please provide a branch name"
        echo "Usage: $0 switch \"branch-name\""
        exit 1
    fi
    
    print_header "Switching to Branch"
    git checkout "$branch_name"
    print_status "Switched to branch '$branch_name'"
}

# Function to show branch information
show_branches() {
    print_header "Branch Information"
    echo "Current branch: $(git branch --show-current)"
    echo
    echo "All branches:"
    git branch -a
}

# Function to show remote information
show_remotes() {
    print_header "Remote Information"
    git remote -v
}

# Function to show help
show_help() {
    echo "DataFin Git Helper Script"
    echo
    echo "Usage: $0 <command> [options]"
    echo
    echo "Commands:"
    echo "  status                    Show current Git status and recent commits"
    echo "  add                       Stage all changes"
    echo "  commit <message>          Commit staged changes with message"
    echo "  push                      Push committed changes to remote"
    echo "  pull                      Pull latest changes from remote"
    echo "  branch <name>             Create and switch to new branch"
    echo "  switch <name>             Switch to existing branch"
    echo "  branches                  Show all branches"
    echo "  remotes                   Show remote repository information"
    echo "  help                      Show this help message"
    echo
    echo "Examples:"
    echo "  $0 status"
    echo "  $0 add"
    echo "  $0 commit \"Add new feature\""
    echo "  $0 push"
    echo "  $0 branch feature/new-feature"
    echo "  $0 switch main"
}

# Main script logic
main() {
    check_directory
    
    case "$1" in
        "status")
            show_status
            ;;
        "add")
            add_all
            ;;
        "commit")
            commit_changes "$2"
            ;;
        "push")
            push_changes
            ;;
        "pull")
            pull_latest
            ;;
        "branch")
            create_branch "$2"
            ;;
        "switch")
            switch_branch "$2"
            ;;
        "branches")
            show_branches
            ;;
        "remotes")
            show_remotes
            ;;
        "help"|"--help"|"-h"|"")
            show_help
            ;;
        *)
            print_error "Unknown command: $1"
            echo "Use '$0 help' for usage information"
            exit 1
            ;;
    esac
}

# Run main function with all arguments
main "$@"
