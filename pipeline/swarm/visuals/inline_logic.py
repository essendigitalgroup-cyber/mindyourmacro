            # 2. Process Inline Visuals
            for item in plan.get('inline', []):
                logger.info(f"🎨 Processing Inline Visual: {item.get('context_match')}")
                insertion_md = ""
                
                tool_type = item.get('tool', '').lower()
                if any(x in tool_type for x in ['image', 'gemini', 'cogview', 'ai image']):
                    vap_prompt = f"{item['v_prompt']} professional photography, natural lighting, sharp focus, 4K, corporate institutional style."
                    
                    # Dedup check before even generating
                    if f"{item['filename']}" in enhanced_content:
                        logger.info(f"⏭️ Image already mentioned in content: {item['filename']}")
                        continue

                    url_or_path = self.gemini.generate_image(vap_prompt)
                    if url_or_path:
                        local_fn = item['filename']
                        local_p = os.path.join(self.assets_dir, local_fn)
                        if self.gemini.download_image(url_or_path, local_p):
                            insertion_md = f"\n\n![{item.get('alt', 'Macro analysis visual')}](/assets/images/posts/{local_fn})\n\n"
                            logger.info(f"✅ Image downloaded: {local_fn}")
                    
                    # Throttle
                    import time
                    time.sleep(5)
                
                elif item['tool'] == 'chart':
                    path = self.chart_builder.build_price_chart(ticker="GC=F", title=item.get('alt'))
                    if path:
                        insertion_md = f"\n\n{{% include_relative {path.replace('/assets/', '')} %}}\n\n"

                elif item['tool'] == 'table':
                    fee_data = self._get_fee_data()
                    if fee_data:
                        html_table = self.gt_builder.build_fee_table(fee_data)
                        if html_table:
                            insertion_md = f"\n\n{html_table}\n\n"

                if insertion_md:
                    enhanced_content = self._find_and_insert(enhanced_content, item.get('context_match'), insertion_md)

            return enhanced_content
