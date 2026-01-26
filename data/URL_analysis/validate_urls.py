"""
Canadian PR Programs - URL Validator Script
============================================

This script:
1. Loads the PR programs JSON file
2. Validates each URL (HTTP 200 check)
3. Creates a report of INVALID URLs
4. Outputs a new JSON with invalid URLs for easy reference

Usage:
    python validate_urls.py --input pr-programs-corrected.json --output invalid_urls_report.json

Dependencies:
    pip install requests
"""

import json
import requests
import sys
import time
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime
import argparse

class URLValidator:
    def __init__(self, timeout=5, delay=0.5):
        """
        Initialize the validator
        
        Args:
            timeout: Request timeout in seconds
            delay: Delay between requests (to be respectful to servers)
        """
        self.timeout = timeout
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Canadian PR Agent - URL Validator)'
        })
        
    def validate_url(self, url: str) -> Tuple[bool, int, str]:
        """
        Validate a single URL
        
        Args:
            url: URL to validate
            
        Returns:
            Tuple of (is_valid, status_code, error_message)
        """
        try:
            # Try HEAD request first (faster)
            response = self.session.head(url, timeout=self.timeout, allow_redirects=True)
            
            if response.status_code == 200:
                return True, response.status_code, ""
            elif response.status_code in [301, 302, 303, 307, 308]:
                return False, response.status_code, f"Redirect ({response.status_code})"
            elif response.status_code == 404:
                return False, response.status_code, "Not Found"
            elif response.status_code == 403:
                return False, response.status_code, "Forbidden (may need GET)"
            elif response.status_code == 500:
                return False, response.status_code, "Server Error"
            else:
                return False, response.status_code, f"HTTP {response.status_code}"
                
        except requests.Timeout:
            return False, 0, "Timeout"
        except requests.ConnectionError:
            return False, 0, "Connection Error"
        except requests.RequestException as e:
            return False, 0, f"Request Error: {str(e)[:50]}"
        except Exception as e:
            return False, 0, f"Error: {str(e)[:50]}"
    
    def validate_all_urls(self, pr_programs: Dict) -> Dict:
        """
        Validate all URLs in the PR programs dictionary
        
        Args:
            pr_programs: Dictionary of PR programs with URLs
            
        Returns:
            Dictionary with validation results
        """
        results = {
            'metadata': {
                'total_programs': 0,
                'total_urls': 0,
                'valid_urls': 0,
                'invalid_urls': 0,
                'validation_date': datetime.now().isoformat(),
                'timeout_seconds': self.timeout
            },
            'invalid_by_program': {}
        }
        
        total_programs = 0
        total_urls = 0
        valid_count = 0
        invalid_count = 0
        
        for program_name, urls in pr_programs.items():
            if program_name == 'metadata':
                continue
            
            total_programs += 1
            invalid_urls_for_program = []
            
            print(f"\n🔍 Validating: {program_name}")
            print(f"   URLs to check: {len(urls)}")
            
            for idx, url in enumerate(urls, 1):
                if not url.startswith('http'):
                    # Skip invalid URL formats
                    print(f"   [{idx}/{len(urls)}] ⚠️  INVALID FORMAT: {url[:60]}")
                    invalid_urls_for_program.append({
                        'url': url,
                        'status_code': 0,
                        'reason': 'Invalid URL format (not HTTP/HTTPS)'
                    })
                    total_urls += 1
                    invalid_count += 1
                    continue
                
                is_valid, status_code, error_msg = self.validate_url(url)
                total_urls += 1
                
                if is_valid:
                    print(f"   [{idx}/{len(urls)}] ✅ OK (200): {url[:70]}")
                    valid_count += 1
                else:
                    print(f"   [{idx}/{len(urls)}] ❌ INVALID ({status_code}): {url[:60]}")
                    print(f"       Reason: {error_msg}")
                    invalid_urls_for_program.append({
                        'url': url,
                        'status_code': status_code,
                        'reason': error_msg
                    })
                    invalid_count += 1
                
                # Be respectful to servers
                time.sleep(self.delay)
            
            # Add to results if there are invalid URLs
            if invalid_urls_for_program:
                results['invalid_by_program'][program_name] = invalid_urls_for_program
        
        results['metadata']['total_programs'] = total_programs
        results['metadata']['total_urls'] = total_urls
        results['metadata']['valid_urls'] = valid_count
        results['metadata']['invalid_urls'] = invalid_count
        results['metadata']['success_rate'] = f"{(valid_count/total_urls)*100:.2f}%" if total_urls > 0 else "0%"
        
        return results

def load_json_file(filepath: str) -> Dict:
    """Load JSON file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ Error: File '{filepath}' not found")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"❌ Error: Invalid JSON in '{filepath}'")
        sys.exit(1)

def save_json_file(filepath: str, data: Dict) -> None:
    """Save JSON file"""
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"\n✅ Results saved to: {filepath}")
    except Exception as e:
        print(f"❌ Error saving file: {e}")
        sys.exit(1)

def print_summary(results: Dict) -> None:
    """Print validation summary"""
    meta = results['metadata']
    invalid_programs = len(results['invalid_by_program'])
    
    print("\n" + "="*80)
    print("📊 VALIDATION SUMMARY")
    print("="*80)
    print(f"Total Programs:     {meta['total_programs']}")
    print(f"Total URLs:         {meta['total_urls']}")
    print(f"Valid URLs:         {meta['valid_urls']} ✅")
    print(f"Invalid URLs:       {meta['invalid_urls']} ❌")
    print(f"Success Rate:       {meta['success_rate']}")
    print(f"Programs with Issues: {invalid_programs}")
    print(f"Validation Date:    {meta['validation_date']}")
    print("="*80)
    
    if invalid_programs > 0:
        print(f"\n⚠️  PROGRAMS WITH INVALID URLS ({invalid_programs}):\n")
        for program in sorted(results['invalid_by_program'].keys()):
            invalid_list = results['invalid_by_program'][program]
            print(f"  • {program} ({len(invalid_list)} invalid)")
            for item in invalid_list:
                print(f"    - Status {item['status_code']}: {item['reason']}")
                print(f"      URL: {item['url']}")
    else:
        print("\n🎉 All URLs are valid!")

def main():
    parser = argparse.ArgumentParser(
        description='Validate Canadian PR Programs URLs',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python validate_urls.py --input pr-programs-corrected.json
  python validate_urls.py --input pr-programs-corrected.json --output invalid_urls.json
  python validate_urls.py --input pr-programs-corrected.json --timeout 10 --delay 1
        """
    )
    
    parser.add_argument(
        '--input', '-i',
        default='pr-programs-corrected.json',
        help='Input JSON file with PR programs (default: pr-programs-corrected.json)'
    )
    
    parser.add_argument(
        '--output', '-o',
        default='invalid_urls_report.json',
        help='Output JSON file for invalid URLs (default: invalid_urls_report.json)'
    )
    
    parser.add_argument(
        '--timeout', '-t',
        type=int,
        default=5,
        help='Request timeout in seconds (default: 5)'
    )
    
    parser.add_argument(
        '--delay', '-d',
        type=float,
        default=0.5,
        help='Delay between requests in seconds (default: 0.5)'
    )
    
    args = parser.parse_args()
    
    print("="*80)
    print("🚀 Canadian PR Programs - URL Validator")
    print("="*80)
    print(f"Input file:  {args.input}")
    print(f"Output file: {args.output}")
    print(f"Timeout:     {args.timeout}s")
    print(f"Delay:       {args.delay}s")
    print("="*80)
    
    # Load PR programs
    print("\n📂 Loading PR programs...")
    pr_programs = load_json_file(args.input)
    metadata = pr_programs.get('metadata', {})
    print(f"✅ Loaded {len([k for k in pr_programs if k != 'metadata'])} programs")
    
    # Validate URLs
    print("\n🔍 Starting URL validation...")
    print("   (This may take a few minutes depending on the number of URLs)\n")
    
    validator = URLValidator(timeout=args.timeout, delay=args.delay)
    results = validator.validate_all_urls(pr_programs)
    
    # Print summary
    print_summary(results)
    
    # Save results
    save_json_file(args.output, results)
    
    print("\n💡 Next Steps:")
    print("   1. Review the output file for invalid URLs")
    print("   2. Provide the invalid URLs list to the AI for correction")
    print("   3. AI will provide corrected URLs")
    print("   4. Update the main JSON with corrected URLs")
    print("\n✨ Done!")

if __name__ == '__main__':
    main()