/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   heap_utils.c                                       :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: faribeir <faribeir@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/30 13:30:08 by faribeir          #+#    #+#             */
/*   Updated: 2026/12/30 13:30:11 by faribeir         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static int	req_less(t_request a, t_request b)
{
	if (a.key != b.key)
		return (a.key < b.key);
	return (a.coder_id < b.coder_id);
}

static void	req_swap(t_request *a, t_request *b)
{
	t_request	tmp;

	tmp = *a;
	*a = *b;
	*b = tmp;
}

void	heap_sift_up(t_heap *h, int i)
{
	int	parent;

	while (i > 0)
	{
		parent = (i - 1) / 2;
		if (!req_less(h->data[i], h->data[parent]))
			return ;
		req_swap(&h->data[i], &h->data[parent]);
		i = parent;
	}
}

void	heap_sift_down(t_heap *h, int i)
{
	int	smallest;
	int	left;
	int	right;

	while (1)
	{
		smallest = i;
		left = 2 * i + 1;
		right = 2 * i + 2;
		if (left < h->size && req_less(h->data[left], h->data[smallest]))
			smallest = left;
		if (right < h->size && req_less(h->data[right], h->data[smallest]))
			smallest = right;
		if (smallest == i)
			return ;
		req_swap(&h->data[i], &h->data[smallest]);
		i = smallest;
	}
}
